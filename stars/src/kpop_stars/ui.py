"""Pickers with the illustrated portraits."""
from sims4.localization import LocalizationHelperTuning
from sims4.resources import Key
from ui.ui_dialog_notification import UiDialogNotification
from ui.ui_dialog_picker import ObjectPickerRow, UiObjectPicker

from kpop_stars import creation, data
from kpop_stars.log import guarded


def raw(text):
    return LocalizationHelperTuning.get_raw_text(text)


def _text(text):
    return lambda *_, **__: raw(text)


def notify(sim_info, text):
    UiDialogNotification.TunableFactory().default(
        sim_info, title=_text('K-pop Stars'), text=_text(text)).show_dialog()


def _pick(sim_info, title, text, options, on_pick):
    """options is a list of (name, description, portrait, value)."""
    dialog = UiObjectPicker.TunableFactory().default(
        sim_info, title=_text(title), text=_text(text),
        picker_type=UiObjectPicker.UiObjectPickerObjectPickerType.OBJECT)
    for index, (name, description, portrait, _) in enumerate(options):
        dialog.add_row(ObjectPickerRow(option_id=index, tag=index, icon=Key(data.PORTRAIT_TYPE, portrait, 0),
                                       name=raw(name), row_description=raw(description)))

    @guarded
    def on_response(result):
        if result.accepted:
            tags = result.get_result_tags()
            if tags:
                on_pick(options[tags[0]][3])

    dialog.add_listener(on_response)
    dialog.show_dialog()


def _members(group):
    return [data.STARS[i] for i in group['stars']]


def _pick_group(sim_info, text, on_pick):
    options = [(g['name'], ', '.join(s['name'] for s in _members(g)), _members(g)[0]['portrait'], g) for g in data.GROUPS]
    _pick(sim_info, 'Choose a Group', text, options, on_pick)


def _report(sim_info, name, made, homes):
    if not made:
        notify(sim_info, '{}: nobody new to add. They are already in this save, or only teens are left, '
                         'and teens need an adult in the household.'.format(name))
        return
    where = 'a new household' if homes == 1 else '{} new households'.format(homes)
    notify(sim_info, '{} joined your save as {}. Save the game, then open Manage Worlds > Manage Households '
                     'to edit them or move them in.'.format(', '.join(s['name'] for s in made), where))


@guarded
def add_group(sim_info):
    def chosen(group):
        _report(sim_info, group['name'], *creation.create(group['name'], _members(group)))
    _pick_group(sim_info, 'Every member is added as a new Sim.', chosen)


@guarded
def add_star(sim_info):
    def chosen_star(star):
        if star['teen']:
            notify(sim_info, '{} is a teen, and teens cannot live alone. Add the whole group instead.'.format(star['name']))
            return
        _report(sim_info, star['name'], *creation.create(star['name'], [star]))

    def chosen_group(group):
        options = [(s['name'], 'Teen' if s['teen'] else group['name'], s['portrait'], s) for s in _members(group)]
        _pick(sim_info, 'Choose a Star', group['name'], options, chosen_star)
    _pick_group(sim_info, 'Which group is the star in?', chosen_group)
