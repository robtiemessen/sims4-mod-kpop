"""Pickers and notifications."""
from sims4.resources import Key
from ui.ui_dialog_notification import UiDialogNotification
from ui.ui_dialog_picker import ObjectPickerRow, UiObjectPicker

from kpop_fandom import data, fandom
from kpop_fandom.log import guarded


def _text(text):
    return lambda *_, **__: fandom.raw(text)


def notify(sim_info, title, text):
    dialog = UiDialogNotification.TunableFactory().default(sim_info, title=_text(title), text=_text(text))
    dialog.show_dialog()


def _pick(sim_info, title, text, options, on_pick):
    """options is a list of (name, description, value)."""
    dialog = UiObjectPicker.TunableFactory().default(
        sim_info, title=_text(title), text=_text(text),
        picker_type=UiObjectPicker.UiObjectPickerObjectPickerType.OBJECT)
    icon = Key(*data.PICKER_ICON)
    for index, (name, description, _) in enumerate(options):
        dialog.add_row(ObjectPickerRow(
            option_id=index, tag=index, icon=icon,
            name=fandom.raw(name), row_description=fandom.raw(description)))

    @guarded
    def on_response(result):
        if not result.accepted:
            return
        tags = result.get_result_tags()
        if tags:
            on_pick(options[tags[0]][2])

    dialog.add_listener(on_response)
    dialog.show_dialog()


@guarded
def pick_group(sim_info):
    def chosen(group):
        fandom.set_group(sim_info, group)
        fandom.give_buff(sim_info, 'new_fan', 'From joining the {} fandom'.format(group['name']))
        if group['members']:
            pick_bias(sim_info)

    options = [(g['name'], g['fandom'] or 'K-pop', g) for g in data.GROUPS]
    _pick(sim_info, 'Pick a Favourite Group', 'Who does {} stan?'.format(sim_info.first_name), options, chosen)


@guarded
def pick_bias(sim_info):
    group = fandom.group_of(sim_info)
    if group is None or not group['members']:
        return
    options = [(member, group['name'], i) for i, member in enumerate(group['members'])]
    _pick(sim_info, 'Pick a Bias', 'Favourite member of {}?'.format(group['name']), options,
          lambda index: fandom.set_bias(sim_info, index))
