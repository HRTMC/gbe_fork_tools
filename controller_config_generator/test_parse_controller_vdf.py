# tests for parse_controller_vdf.py
# run them from this folder: python -m unittest test_parse_controller_vdf -v
import os
import tempfile
import unittest

import parse_controller_vdf


def kv(key, value):
    return f'"{key}" "{value}"\n'


def obj(key, *children):
    return f'"{key}"\n{{\n' + ''.join(children) + '}\n'


def binding_input(input_name, *bindings):
    # input -> activators -> Full_Press -> bindings -> binding
    return obj(input_name, obj('activators', obj('Full_Press', obj('bindings', *[kv('binding', b) for b in bindings]))))


def group(group_id, mode, *inputs, gameactions=None):
    children = [kv('id', group_id), kv('mode', mode), obj('inputs', *inputs)]
    if gameactions:
        children.append(obj('gameactions', *[kv(k, v) for k, v in gameactions]))
    return obj('group', *children)


def preset(preset_id, name, **sources):
    # sources: group id -> 'source active|inactive'
    return obj('preset', kv('id', preset_id), kv('name', name), obj('group_source_bindings', *[kv(gid, state) for gid, state in sources.items()]))


# one action set, and one action layer on top of it
TEST_VDF = obj('controller_mappings',
    kv('version', '3'),
    obj('actions', obj('OnFoot')),
    obj('action_layers', obj('QuickMenu')),
    group('1', 'switches',
        binding_input('left_bumper', 'game_action OnFoot melee, Melee, , '),
        binding_input('button_menu', 'controller_action SCREENSHOT, , '),
        # a rear button with a shortcut for jump
        binding_input('button_back_right', 'game_action OnFoot jump, Jump, , ')),
    group('2', 'four_buttons',
        binding_input('button_a', 'game_action OnFoot jump, Jump, , '),
        binding_input('button_x', 'game_action OnFoot interact, Interact, , ')),
    group('3', 'joystick_move', binding_input('click', 'game_action OnFoot scan, Scan, , '), gameactions=[('OnFoot', 'Move')]),
    group('4', 'trigger', gameactions=[('OnFoot', 'fire_analog')]),
    group('5', 'single_button', binding_input('click', 'game_action OnFoot inventory, Inventory, , ')),
    # the layer: the switches have only the Back button, the face buttons only A, and the sticks are taken over without a binding
    group('10', 'switches', binding_input('button_menu', 'game_action QuickMenu close, Close, , ')),
    group('11', 'four_buttons',
        binding_input('button_a', 'game_action QuickMenu SELECT, Select, , ', 'game_action OnFoot jump, Jump, , ')),
    group('12', 'joystick_move', gameactions=[('OnFoot', 'Move')]),
    group('13', 'joystick_move'),
    group('14', 'single_button', binding_input('click', 'game_action QuickMenu skip, Skip, , ')),
    preset('1', 'OnFoot', **{'1': 'switch active', '2': 'button_diamond active', '3': 'joystick active', '4': 'left_trigger active', '5': 'center_trackpad active'}),
    preset('2', 'QuickMenu', **{'10': 'switch active', '11': 'button_diamond active', '12': 'joystick active', '13': 'right_joystick active', '14': 'center_trackpad active'}),
)


def buttons_of(lines, action):
    """the buttons of an action (first one of the lines that has the action), as a set"""
    for line in lines:
        name, _, buttons = line.partition('=')
        if name == action:
            return set(buttons.split(','))
    return None


def read_config(directory, name):
    with open(os.path.join(directory, name + '.txt'), encoding='utf-8') as f:
        return [line for line in f.read().split('\n') if line]


class ParseControllerVdfTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        parse_controller_vdf.generate_controller_config(TEST_VDF, cls.tmp.name)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_action_set_and_layer_files(self):
        files = sorted(os.listdir(self.tmp.name))
        self.assertEqual(files, ['OnFoot.txt', 'QuickMenu.txt'])

    def test_action_set(self):
        lines = read_config(self.tmp.name, 'OnFoot')
        self.assertIn('melee=LBUMPER', lines)
        self.assertIn('SCREENSHOT=BACK', lines)          # builtin Steam action: the Share button
        self.assertEqual(buttons_of(lines, 'jump'), {'A', 'RPADDLE2'})
        self.assertIn('Move=LJOY=joystick_move', lines)
        self.assertIn('scan=LSTICK', lines)
        self.assertIn('fire_analog=LTRIGGER=trigger', lines)
        self.assertIn('inventory=CLICK', lines)          # touchpad click

    def test_rear_buttons_are_not_mapped_to_face_buttons(self):
        lines = read_config(self.tmp.name, 'OnFoot')
        # jump is on A, and the shortcut on the rear button is a paddle: it must not be on X, which is interact
        self.assertEqual(buttons_of(lines, 'jump'), {'A', 'RPADDLE2'})
        self.assertIn('interact=X', lines)
        for line in lines:
            action, _, buttons = line.partition('=')
            if action != 'jump':
                self.assertNotIn('RPADDLE2', buttons)
        # no face button has the actions of another one
        face_buttons = {}
        for line in lines:
            action, _, buttons = line.partition('=')
            for b in buttons.split('=')[0].split(','):
                if b in ('A', 'B', 'X', 'Y'):
                    face_buttons.setdefault(b, []).append(action)
        self.assertEqual(face_buttons, {'A': ['jump'], 'X': ['interact']})

    def test_layer_bindings(self):
        lines = read_config(self.tmp.name, 'QuickMenu')
        self.assertIn('close=BACK', lines)
        self.assertIn('SELECT=A', lines)
        self.assertIn('jump=A', lines)                   # a layer can bind the actions of the action set below it
        self.assertIn('skip=CLICK', lines)
        # the stick of the layer binds the action of the action set below
        self.assertIn('Move=LJOY=joystick_move', lines)

    def test_layer_does_not_disable_the_inputs_that_it_does_not_bind(self):
        lines = read_config(self.tmp.name, 'QuickMenu')
        # The layer has the switches (only Back is bound), the face buttons (only A is bound) and both sticks, but the other inputs keep the
        # bindings of the action set below it: no action disables them. The terrain manipulator of No Man's Sky needs
        # the bumpers and the triggers of the action set while its layer is active.
        self.assertFalse([l for l in lines if l.startswith('__LAYER')], lines)
        bound = set()
        for line in lines:
            _, _, buttons = line.partition('=')
            bound.update(buttons.split('=')[0].split(','))
        for button in ('LBUMPER', 'RBUMPER', 'START', 'B', 'X', 'Y', 'LSTICK', 'RSTICK', 'LPADDLE1', 'RPADDLE2'):
            self.assertNotIn(button, bound)


if __name__ == '__main__':
    unittest.main()
