#!/usr/bin/env python3
"""Builds dist/KpopFandom from groups.txt and src/."""
import os, sys
import xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'shared'))
import sims4mod as S

VERSION = '1.0.0'
DIST = os.path.join(HERE, 'dist', 'KpopFandom')
STAN_ICON = (S.ICON, 0, 0x39F20A4FE9B6A03A)          # S-Pop preference
MOOD = dict(Angry=14632, Confident=14634, Energized=14636, Happy=14640, Inspired=14641, Playful=14642)
# key: (title, description, mood, weight, sim minutes, icon)
BUFFS = {
    'new_fan': ('Welcome to the Fandom', 'New group, new personality. The rabbit hole of variety shows awaits.', 'Inspired', 1, 240, 0xEC067B178C250F01),
    'streaming': ('Streaming Party', 'Every play counts, and this Sim is counting every play.', 'Happy', 1, 240, 0x362FCEA1198B4533),
    'fanchant': ('Fan Chant Perfected', 'Every name, in order, on beat. Flawless.', 'Energized', 1, 240, 0x23ECFD38BD861B1C),
    'photocards': ('Photocard Bliss', 'Sleeved, sorted and utterly priceless.', 'Happy', 1, 240, 0xEC067B178C250F01),
    'gush': ('Talking About My Bias', 'Anyone who asks gets the full presentation. Anyone who does not ask also gets it.', 'Happy', 1, 180, 0x3789D4F3CE00CB49),
    'same_fandom': ('Found a Fellow Fan', 'Instant friendship, just add lightstick.', 'Happy', 2, 360, 0x7748542CB7918868),
    'debate': ('Friendly Fandom Debate', 'Agreeing to disagree, with charts and sales figures.', 'Playful', 1, 180, 0x23ECFD38BD861B1C),
    'fan_war': ('Fan War!', 'They said WHAT about the last album?', 'Angry', 2, 240, 0xF8A6AE1E4640A94E),
    'comeback': ('Comeback Season', 'Teasers! Concept photos! A title track! Sleep can wait.', 'Energized', 2, 480, 0x7748542CB7918868),
    'stan_pride': ('Certified Stan', 'Being this dedicated takes real talent.', 'Confident', 1, 240, 0xEC067B178C250F01),
}
# class: (tuning name, menu text)
SELF = {
    'KpopPickGroup': 'Pick Favourite Group...',
    'KpopPickBias': 'Pick Bias...',
    'KpopStream': 'Stream the Latest Comeback',
    'KpopFanChant': 'Practise Fan Chant',
    'KpopPhotocards': 'Admire Photocards',
    'KpopLeave': 'Leave the Fandom',
}
# class: (menu text, template interaction, autonomous)
SOCIAL = {
    'KpopGush': ('Gush About Bias', 27903, True),
    'KpopDebate': ('Debate Best K-pop Group', 27903, True),
    'KpopAsk': ('Ask About Favourite K-pop Group', 27903, False),
}
TRAIT_TEMPLATE, HIDDEN_TEMPLATE, BUFF_TEMPLATE = 9604, 102448, 12570
FRIENDLY_MIXERS = 24508
SIMDATA = BUFF_TEMPLATE, TRAIT_TEMPLATE, HIDDEN_TEMPLATE
TEMPLATES = {('buff', BUFF_TEMPLATE), ('trait', TRAIT_TEMPLATE), ('trait', HIDDEN_TEMPLATE)}
TEMPLATES |= {('interaction', t) for _, t, _ in SOCIAL.values()}


def read_groups():
    groups = []
    with open(os.path.join(HERE, 'groups.txt'), encoding='utf-8') as f:
        for number, line in enumerate(f, 1):
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            parts = [p.strip() for p in line.split('|')]
            if len(parts) != 3 or not parts[0]:
                sys.exit('groups.txt line %d: expected "Name | Fandom | Members"' % number)
            groups.append(dict(name=parts[0], fandom=parts[1],
                               members=[m.strip() for m in parts[2].split(',') if m.strip()]))
    groups.sort(key=lambda g: g['name'].lower())
    return groups


class FandomMod(S.Mod):
    def buff(self, key):
        title, description, mood, weight, minutes, icon = BUFFS[key]
        root, (group, data) = self.copy('buff', BUFF_TEMPLATE), self.data(BUFF_TEMPLATE)
        name, desc, key3 = self.text(title), self.text(description), (S.ICON, 0, icon)
        S.put(root, 'T', 'buff_name', '0x%08X' % name)
        S.put(root, 'T', 'buff_description', '0x%08X' % desc)
        S.put(root, 'T', 'icon', S.icon_text(key3))
        S.put(root, 'T', 'mood_type', MOOD[mood])
        S.put(root, 'T', 'mood_weight', weight)
        root.insert(0, ET.fromstring(
            '<V t="enabled" n="_temporary_commodity_info"><U n="enabled"><L n="categories"><E>%s_Buffs</E></L>'
            '<T n="max_duration">%d</T></U></V>' % (mood, minutes)))
        for column, value in dict(buff_name=name, buff_description=desc, icon=(S.SIMDATA_ICON, 0, icon),
                                  mood_type=MOOD[mood], mood_weight=weight).items():
            data.set(column, value)
        return self.add('buff', S.T_BUFF, 'Buff_' + key, root, (group, data))

    def stan_trait(self):
        root, (group, data) = self.copy('trait', TRAIT_TEMPLATE), self.data(TRAIT_TEMPLATE)
        S.drop(root, 'actor_mixers', 'bb_filter_tags', 'buff_replacements', 'buffs', 'super_affordances', 'whim_set')
        name = self.text('K-pop Stan')
        desc = self.text('These Sims live from comeback to comeback. Fan activities also make them Confident, '
                         'but they are quicker to start a fan war when somebody insults their group.')
        for field in ('display_name', 'display_name_gender_neutral'):
            S.put(root, 'T', field, '0x%08X' % name)
        S.put(root, 'T', 'trait_description', '0x%08X' % desc)
        S.put(root, 'T', 'icon', S.icon_text(STAN_ICON))
        data.set('display_name', name)
        data.set('trait_description', desc)
        data.set('icon', (S.SIMDATA_ICON, 0, STAN_ICON[2]))
        if 'display_name_gender_neutral' in data.columns:
            data.set('display_name_gender_neutral', name)
        return self.add('trait', S.T_TRAIT, 'Trait_Stan', root, (group, data))

    def hidden_trait(self, name, label):
        root, (group, data) = self.copy('trait', HIDDEN_TEMPLATE), self.data(HIDDEN_TEMPLATE)
        S.drop(root, 'genders')
        key = self.text(label)
        for field in ('display_name', 'display_name_gender_neutral'):
            S.put(root, 'T', field, '0x%08X' % key)
            if field in data.columns:
                data.set(field, key)
        S.put(root, 'T', 'icon', S.icon_text(STAN_ICON))
        data.set('icon', (S.SIMDATA_ICON, 0, STAN_ICON[2]))
        return self.add('trait', S.T_TRAIT, 'Trait_' + name, root, (group, data))

    def social(self, cls, label, template, autonomous):
        root = self.copy('interaction', template)
        root.set('c', cls)
        root.set('m', self.module + '.interactions')
        S.drop(root, 'display_name_overrides')
        S.put(root, 'T', 'display_name', '0x%08X' % self.text(label))
        S.put(root, 'T', 'allow_autonomous', autonomous)
        tests = S.child(root, 'test_globals')
        # the template is locked to the Music Lover trait; our Python test replaces that
        locks = [t for t in tests if t.get('t') == 'trait']
        if len(locks) != 1:
            raise ValueError('Template %d changed: expected one trait test' % template)
        tests.remove(locks[0])
        return self.add('interaction', S.T_INTERACTION, cls, root)


def main():
    groups = read_groups()
    mod = FandomMod(*S.load_templates(TEMPLATES, SIMDATA), 'KpopFandom', 'kpop_fandom')
    category_id = mod.category('K-pop')

    buffs = {k: mod.buff(k) for k in BUFFS}
    stan = mod.stan_trait()
    for g in groups:
        g['trait'] = mod.hidden_trait('Group_' + S.slug(g['name']), g['name'] + ' Fan')
    biases = [mod.hidden_trait('Bias_%02d' % i, 'K-pop Bias %d' % (i + 1))
              for i in range(max(20, max(len(g['members']) for g in groups)))]
    selves = [mod.self_interaction(c, label, category_id) for c, label in SELF.items()]
    socials = [mod.social(c, *spec) for c, spec in SOCIAL.items()]

    mod.add_strings()

    values = dict(VERSION=VERSION, GROUPS=groups, BIAS_TRAITS=biases, STAN_TRAIT=stan, BUFFS=buffs,
                  SELF_INTERACTIONS=selves, SOCIAL_INTERACTIONS=socials, SIM_OBJECT=S.SIM_OBJECT,
                  FRIENDLY_MIXERS=FRIENDLY_MIXERS, PICKER_ICON=(S.ICON, STAN_ICON[2], 0),
                  COMEBACK_HOURS=24, COMEBACK_CHANCE=0.35)
    data_source = '"""Generated by build.py."""\n' + ''.join('%s = %r\n' % kv for kv in values.items())

    os.makedirs(DIST, exist_ok=True)
    S.write_package(os.path.join(DIST, 'KpopFandom.package'), mod.resources)
    S.build_scripts(os.path.join(DIST, 'KpopFandom.ts4script'), data_source, os.path.join(HERE, 'src'), 'kpop_fandom')
    print('Built KpopFandom: %d artists, %d resources' % (len(groups), len(mod.resources)))


if __name__ == '__main__':
    main()
