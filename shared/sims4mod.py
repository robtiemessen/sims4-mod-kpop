"""Shared by both mods: reads the installed game, writes .package files and compiles .ts4script files.

Templates (layout, animations, icons) are read from your installed copy of The Sims 4,
and scripts are compiled with the Python 3.7 library that ships inside the game.
"""
import ctypes, os, re, shutil, struct, subprocess, sys, tempfile, zipfile, zlib
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

GAME = os.environ.get('SIMS4_APP', '/Applications/EA Games/The Sims 4.app') + '/Contents/'
SIM = GAME + 'Data/Simulation/'

T_BUFF, T_TRAIT, T_INTERACTION, T_CATEGORY = 0x6017E896, 0xCB5FDDC7, 0xE882D22F, 0x03E9D964
T_SIMDATA, T_STBL, T_COMBINED = 0x545AC67A, 0x220557DA, 0x62E94D38
LOCALES = [0, 1, 2, 3, 4, 5, 6, 7, 8, 0xB, 0xC, 0xD, 0xE, 0xF, 0x11, 0x12, 0x13, 0x15]


def fnv32(text):
    h = 0x811C9DC5
    for b in text.lower().encode('utf-8'):
        h = (h * 0x01000193 & 0xFFFFFFFF) ^ b
    return h


# ---------------------------------------------------------------- .package files

def read_index(data):
    count = struct.unpack_from('<I', data, 36)[0]
    pos = struct.unpack_from('<Q', data, 64)[0]
    flags = struct.unpack_from('<I', data, pos)[0]
    pos += 4
    const = {}
    for bit in range(3):
        if flags >> bit & 1:
            const[bit] = struct.unpack_from('<I', data, pos)[0]
            pos += 4
    for _ in range(count):
        head = []
        for bit in range(3):
            if bit in const:
                head.append(const[bit])
            else:
                head.append(struct.unpack_from('<I', data, pos)[0])
                pos += 4
        low, offset, size, full = struct.unpack_from('<IIII', data, pos)
        pos += 16
        method = 0
        if size >> 31:
            method = struct.unpack_from('<H', data, pos)[0]
            pos += 4
        yield head[0], head[1], head[2] << 32 | low, offset, size & 0x7FFFFFFF, full, method


def read_resource(data, entry):
    body = data[entry[3]:entry[3] + entry[4]]
    if entry[6] == 0x5A42:
        return zlib.decompress(body)
    if entry[6] == 0:
        return bytes(body)
    raise ValueError('Unsupported compression 0x%x' % entry[6])


def write_package(path, resources):
    """resources: {(type, group, instance): bytes}"""
    body, index = b'', struct.pack('<I', 0)
    for (t, g, i), content in sorted(resources.items()):
        packed = zlib.compress(content, 9)
        index += struct.pack('<IIIIIIIHH', t, g, i >> 32, i & 0xFFFFFFFF, 96 + len(body),
                             len(packed) | 0x80000000, len(content), 0x5A42, 1)
        body += packed
    header = bytearray(96)
    header[:4] = b'DBPF'
    struct.pack_into('<II', header, 4, 2, 1)
    struct.pack_into('<I', header, 36, len(resources))
    struct.pack_into('<I', header, 44, len(index))
    struct.pack_into('<I', header, 60, 3)
    struct.pack_into('<Q', header, 64, 96 + len(body))
    with open(path, 'wb') as f:
        f.write(bytes(header) + body + index)


def make_stbl(strings):
    entries, length = b'', 0
    for key, text in strings.items():
        raw = text.encode('utf-8')
        entries += struct.pack('<IBH', key, 0, len(raw)) + raw
        length += len(raw) + 1
    return b'STBL' + struct.pack('<HBQHI', 5, 0, len(strings), 0, length) + entries


# ---------------------------------------------------------------- game templates

class CombinedTuning:
    """Reader for the game's packed tuning file."""

    def __init__(self, data):
        self.d = data
        table = self.rel(8)
        doc = self.rel(table + 20)
        self.top, self.strings = self.rel(doc + 4), self.rel(doc + 12)
        self.string_count = self.u(doc + 16)
        groups = self.kids(self.top)
        self.merged = {self.attrs(n)['x']: n for n in self.kids(groups[0])}
        self.groups = groups[1:]

    def u(self, o): return struct.unpack_from('<I', self.d, o)[0]

    def rel(self, o):
        v = struct.unpack_from('<i', self.d, o)[0]
        return None if v == -0x80000000 else o + v

    def s(self, index):
        o = self.rel(self.strings + 4 * index)
        return self.d[o:self.d.index(b'\0', o)].decode('utf-8')

    def refs(self, o):
        out = []
        while o is not None:
            r = self.rel(o)
            if r is None:
                break
            out.append(r)
            o += 4
        return out

    def text(self, n):
        i = self.u(n)
        return self.s(i) if i < self.string_count else ''

    def attrs(self, n): return {self.text(a): self.s(self.u(a + 4)) for a in self.refs(self.rel(n + 4))}
    def kids(self, n): return self.refs(self.rel(n + 8))

    def element(self, n):
        tag, attrs = self.text(n), self.attrs(n)
        if tag == 'r' and 'x' in attrs:
            n = self.merged[attrs.pop('x')]
            base = self.attrs(n)
            base.pop('x')
            tag, attrs = self.text(n), dict(base, **attrs)
        out = ET.Element(tag, attrs)
        for k in self.kids(n):
            if self.rel(k + 4) is None and self.rel(k + 8) is None and self.text(k) not in ('T', 'E', 'V', 'U', 'L', 'I'):
                out.text = self.text(k)
            else:
                out.append(self.element(k))
        return out

    def find(self, wanted):
        """wanted: set of (instance type, id)"""
        found, used = {}, set()
        for g in self.groups:
            for n in self.kids(g):
                a = self.attrs(n)
                key = a.get('i'), int(a.get('s', 0))
                used.add(key)
                if key in wanted:
                    found[key] = self.element(n)
        return found, used


class SimData:
    """An EA SimData resource whose columns can be overwritten in place."""

    def __init__(self, data):
        self.d = bytearray(data)
        u = lambda o: struct.unpack_from('<I', self.d, o)[0]
        rel = lambda o: o + struct.unpack_from('<i', self.d, o)[0]
        string = lambda o: bytes(self.d[o:self.d.index(b'\0', o)]).decode()
        table = rel(8)
        schema, row = rel(table + 8), rel(table + 20)
        self.name_offset, self.hash_offset = rel(table), table + 4
        self.columns = {}
        for c in range(u(schema + 20)):
            o = rel(schema + 16) + 20 * c
            self.columns[string(rel(o))] = struct.unpack_from('<H', self.d, o + 8)[0], row + u(o + 12)

    def set(self, column, value):
        kind, offset = self.columns[column]
        if kind == 0x14:                       # localisation key
            struct.pack_into('<I', self.d, offset, value)
        elif kind == 0x13:                     # resource key: instance, type, group
            t, g, i = value
            struct.pack_into('<QII', self.d, offset, i, t, g)
        elif kind == 0x12:                     # tuning reference
            struct.pack_into('<Q', self.d, offset, value)
        elif kind == 0x06:                     # int32
            struct.pack_into('<i', self.d, offset, value)
        else:
            raise ValueError('Column %s has type 0x%x' % (column, kind))

    def finish(self, name):
        end = self.d.index(b'\0', self.name_offset)
        if end != len(self.d) - 1:
            raise ValueError('SimData name is not the last string')
        struct.pack_into('<I', self.d, self.hash_offset, fnv32(name))
        return bytes(self.d[:self.name_offset]) + name.encode() + b'\0'


# ---------------------------------------------------------------- mod content

SELF_TEMPLATE, CATEGORY_TEMPLATE, SIM_OBJECT = 375850, 308259, 14965
ICON = 0x2F7D0004                # icon type used in tuning XML
SIMDATA_ICON = 0x00B2D882        # the same icon as the game's SimData refers to it


def child(parent, name): return next((e for e in parent if e.get('n') == name), None)


def put(parent, tag, name, text):
    e = child(parent, name)
    if e is None:
        e = ET.SubElement(parent, tag, n=name)
    e.text = str(text)
    e.attrib.pop('p', None)


def drop(parent, *names):
    for name in names:
        e = child(parent, name)
        if e is not None:
            parent.remove(e)


def icon_text(key): return '%08x:%08x:%016x' % key


class Mod:
    """Collects the resources and text of one mod."""

    def __init__(self, templates, simdata, used, prefix, module):
        self.prefix, self.module = prefix, module
        self.templates, self.simdata, self.used = templates, simdata, used
        self.resources, self.strings, self.ids = {}, {}, set()

    def text(self, value):
        key = fnv32(self.prefix + ':' + value)
        if self.strings.setdefault(key, value) != value:
            raise ValueError('String hash collision: ' + value)
        return key

    def add(self, kind, resource_type, name, root, simdata=None):
        full = self.prefix + '_' + name
        i = fnv32(full)
        if (kind, i) in self.used or (kind, i) in self.ids:
            raise ValueError('ID collision: ' + full)
        self.ids.add((kind, i))
        root.set('n', full)
        root.set('s', str(i))
        ET.indent(root) if hasattr(ET, 'indent') else None
        self.resources[resource_type, 0, i] = b'<?xml version="1.0" encoding="utf-8"?>\n' + ET.tostring(root, encoding='utf-8')
        if simdata is not None:
            group, data = simdata
            self.resources[T_SIMDATA, group, i] = data.finish(full)
        return i

    def add_strings(self):
        stbl, base = make_stbl(self.strings), fnv32(self.prefix + '_Strings')
        for locale in LOCALES:
            self.resources[T_STBL, 0x80000000, locale << 56 | base] = stbl

    def copy(self, kind, instance): return ET.fromstring(ET.tostring(self.templates[kind, instance]))
    def data(self, instance):
        group, data = self.simdata[instance]
        return group, SimData(data)

    def category(self, label):
        root = self.copy('pie_menu_category', CATEGORY_TEMPLATE)
        drop(root, '_parent')
        put(root, 'T', '_display_name', '0x%08X' % self.text(label))
        return self.add('pie_menu_category', T_CATEGORY, 'Category', root)

    def self_interaction(self, cls, label, category):
        root = self.copy('interaction', SELF_TEMPLATE)
        drop(root, 'debug', 'outcome')
        root.set('c', cls)
        root.set('m', self.module + '.interactions')
        put(root, 'T', 'category', category)
        put(root, 'T', 'display_name', '0x%08X' % self.text(label))
        put(root, 'T', 'allow_autonomous', 'False')
        return self.add('interaction', T_INTERACTION, cls, root)


def load_templates(kinds, simdata_ids=()):
    """kinds: extra (kind, ID) templates, next to the menu category and self interaction every mod needs."""
    wanted = {('interaction', SELF_TEMPLATE), ('pie_menu_category', CATEGORY_TEMPLATE)} | set(kinds)
    with open(SIM + 'SimulationDeltaBuild0.package', 'rb') as f:
        package = f.read()
    simdata, combined = {}, None
    for entry in read_index(package):
        if entry[0] == T_COMBINED:
            combined = read_resource(package, entry)
        elif entry[0] == T_SIMDATA and entry[2] in simdata_ids:
            simdata[entry[2]] = entry[1], read_resource(package, entry)
    templates, used = CombinedTuning(combined).find(wanted)
    missing = wanted - set(templates)
    if missing or len(simdata) != len(simdata_ids):
        sys.exit('This game version no longer has the templates: %s' % (missing or 'SimData'))
    return templates, simdata, used


def slug(name): return re.sub(r'\W+', '_', name).strip('_')


# ---------------------------------------------------------------- scripts

COMPILER = r'''
import importlib._bootstrap_external as b, sys
src, out, label = sys.argv[1:]
code = compile(open(src, encoding='utf-8').read(), label, 'exec', dont_inherit=True)
open(out, 'wb').write(b._code_to_timestamp_pyc(code, 0, 0))
'''


def run_game_python(argv):
    """Child process: run a script inside the game's own Python 3.7."""
    lib = ctypes.CDLL(GAME + 'Frameworks/libpython370.dylib')
    lib.Py_SetProgramName.argtypes = [ctypes.c_wchar_p]
    lib.Py_SetProgramName('py37')
    lib.Py_InitializeEx(0)
    with open(argv[0], encoding='utf-8') as f:
        source = 'import sys\nsys.argv = %r\n' % (argv,) + f.read()
    failed = lib.PyRun_SimpleStringFlags(source.encode(), None)
    lib.Py_FinalizeEx()
    os._exit(1 if failed else 0)


def game_python(script, *args, home):
    env = dict(os.environ, PYTHONHOME=home, PYTHONPATH=home + '/lib/python3.7', PYTHONDONTWRITEBYTECODE='1')
    subprocess.run([sys.executable, '-E', os.path.abspath(__file__), '--py37', script, *args], env=env, check=True)


def unpack_library(home):
    """Python's standard library from the game, so the game's Python can start on its own."""
    with zipfile.ZipFile(SIM + 'Gameplay/base.zip') as z:
        for n in z.namelist():
            if n.startswith('lib/') and not n.endswith('/'):
                out = os.path.join(home, 'lib/python3.7', os.path.relpath(n, 'lib'))
                os.makedirs(os.path.dirname(out), exist_ok=True)
                with open(out, 'wb') as f:
                    f.write(z.read(n))


def build_scripts(target, data_source, src, name):
    with tempfile.TemporaryDirectory() as tmp:
        unpack_library(os.path.join(tmp, 'home'))
        compiler, generated = os.path.join(tmp, 'compiler.py'), os.path.join(tmp, 'data.py')
        with open(compiler, 'w') as f:
            f.write(COMPILER)
        with open(generated, 'w', encoding='utf-8') as f:
            f.write(data_source)
        package = os.path.join(src, name)
        sources = {n: os.path.join(package, n) for n in sorted(os.listdir(package)) if n.endswith('.py')}
        sources['data.py'] = generated
        def compile_one(item):
            module, path = item
            game_python(compiler, path, os.path.join(tmp, module + 'c'), name + '/' + module, home=os.path.join(tmp, 'home'))

        with ThreadPoolExecutor(4) as pool:
            list(pool.map(compile_one, sources.items()))
        with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as z:
            for module in sources:
                z.write(os.path.join(tmp, module + 'c'), name + '/' + module + 'c')


if __name__ == '__main__' and sys.argv[1:2] == ['--py37']:
    run_game_python(sys.argv[2:])
