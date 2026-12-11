import json
import unittest
from unittest.mock import patch
import hardware_qa as h

DMI = '''Handle 0x0001, DMI type 16, 23 bytes\nPhysical Memory Array\n\tLocation: System Board Or Motherboard\n\tUse: System Memory\n\tMaximum Capacity: 64 GB\n\tNumber Of Devices: 2\n\nHandle 0x0002, DMI type 17, 84 bytes\nMemory Device\n\tSize: 16 GB\n\tLocator: DIMM 0\n\tType: DDR4\n\tSerial Number: PRIVATE\n\nHandle 0x0003, DMI type 17, 84 bytes\nMemory Device\n\tSize: No Module Installed\n\tLocator: DIMM 1\n'''

class Tests(unittest.TestCase):
    def test_size(self):
        self.assertEqual(h.parse_size('16 GB'), 16 * 1024**3)
        self.assertIsNone(h.parse_size('Unknown'))
        self.assertEqual(h.parse_size('123 kB'), 123*1024)
    def test_firmware(self):
        x = h.parse_dmidecode(DMI)
        self.assertEqual(x['arrays'][0]['maximum_capacity_bytes'], 64*1024**3)
        self.assertEqual([d['populated'] for d in x['devices']], [True, False])
        self.assertNotIn('PRIVATE', json.dumps(x))
    def test_unknown_size(self):
        x = h.parse_dmidecode(DMI.replace('Size: 16 GB', 'Size: Unknown'))
        self.assertIsNone(x['devices'][0]['populated'])
    def test_allowlist_and_arguments(self):
        self.assertIn('error', h.invoke_tool('sh', {'command': 'echo bad'}))
        with patch.dict(h.TOOLS, {'inspect_cpu': lambda: {'ok': True}}):
            self.assertIn('error', h.invoke_tool('inspect_cpu', {'command': 'echo bad'}))
            self.assertIn('error', h.invoke_tool('inspect_cpu', 'not json'))
            self.assertEqual(h.invoke_tool('inspect_cpu', {}), {'ok': True})
    def test_nonroot_no_dmi(self):
        with patch.object(h.os, 'geteuid', return_value=1000), patch.object(h, 'run_fixed') as run:
            self.assertIn('error', h.memory()['firmware'])
            run.assert_not_called()
    def test_storage(self):
        raw = {'output': json.dumps({'blockdevices': [{'name': 'nvme0n1', 'type': 'disk', 'size': 1024, 'tran': 'nvme', 'rota': False, 'model': 'Drive', 'serial': 'SECRET', 'children': [{'name': 'nvme0n1p1', 'type': 'part'}]}]})}
        with patch.object(h, 'run_fixed', return_value=raw):
            result = h.storage()
            self.assertEqual(result['disks'][0]['tran'], 'nvme')
            self.assertNotIn('SECRET', json.dumps(result))
    def test_url_refuses_remote(self):
        for url in ('http://example.com', 'http://127.0.0.1.evil.com', 'http://evil@localhost', 'http://localhost/path'):
            with self.assertRaises(ValueError): h.ollama_chat(url, 'model', [])
    def test_tool_loop_and_followup(self):
        replies = iter([{'role': 'assistant', 'tool_calls': [{'function': {'name': 'inspect_cpu', 'arguments': {}}}]}, {'role': 'assistant', 'content': 'CPU response'}])
        with patch.object(h, 'ollama_chat', side_effect=lambda *args: next(replies)), patch.dict(h.TOOLS, {'inspect_cpu': lambda: {'model': 'test'}}):
            messages = [{'role': 'user', 'content': 'CPU?'}]
            self.assertEqual(h.answer(messages, 'http://localhost:11434', 'x'), 'CPU response')
            self.assertEqual(messages[2]['role'], 'tool')
            self.assertEqual(messages[3]['content'], 'CPU response')

if __name__ == '__main__': unittest.main()
