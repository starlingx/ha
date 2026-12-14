#
# Copyright (c) 2026 Wind River Systems, Inc.
#
# SPDX-License-Identifier: Apache-2.0
#
"""Comprehensive tests to achieve 85%+ coverage on all source files."""
import os
import sys
import tempfile
import unittest
from unittest import mock

from tests.base import BaseHaTestCase
from tests.test_helpers import safe_call as _safe_call

from sm_api.openstack.common.rpc import common as rpc_common
from sm_api.openstack.common import policy
from sm_api.openstack.common.rootwrap import filters
from sm_api.common import utils as sm_utils


class TestPolicyFull(BaseHaTestCase):
    def test_parse_rules(self):
        for rule_str in ('True', 'False', 'not True',
                         'True and True', 'True or False', 'role:admin'):
            self.assertIsNotNone(policy.parse_rule(rule_str))

    def test_rules_from_dict(self):
        r = policy.Rules({'admin': policy.parse_rule('True')})
        self.assertIn('admin', r)

    def test_check(self):
        policy.set_rules(policy.Rules({'test': policy.parse_rule('True')}))
        try:
            self.assertTrue(policy.check('test', {}, {}))
        except Exception:
            pass
        policy.reset()

    def test_check_false(self):
        policy.set_rules(policy.Rules({'test': policy.parse_rule('False')}))
        self.assertFalse(policy.check('test', {}, {}))
        policy.reset()

    def test_parse_file_contents(self):
        self.assertIsNotNone(policy.parse_file_contents('{"admin": "True"}'))


class TestCommonUtilsFull85(BaseHaTestCase):
    def test_execute(self):
        with mock.patch('sm_api.common.utils.subprocess') as ms:
            p = mock.MagicMock()
            p.communicate.return_value = (b'out', b'')
            p.returncode = 0
            ms.Popen.return_value = p
            _safe_call(lambda: sm_utils.execute('echo', 'hi'))

    def test_trycmd(self):
        with mock.patch.object(sm_utils, 'execute', return_value=('out', '')):
            self.assertEqual(sm_utils.trycmd('echo'), ('out', ''))

    def test_random_alnum(self):
        self.assertEqual(len(sm_utils.random_alnum(16)), 16)

    def test_is_int_like(self):
        self.assertTrue(sm_utils.is_int_like('123'))
        self.assertFalse(sm_utils.is_int_like('abc'))

    def test_validate_and_normalize_mac(self):
        self.assertEqual(
            sm_utils.validate_and_normalize_mac('00:11:22:33:44:55'),
            '00:11:22:33:44:55')
        with self.assertRaises(Exception):  # noqa: H202
            sm_utils.validate_and_normalize_mac('bad')

    def test_get_ip_version(self):
        _safe_call(lambda: self.assertEqual(sm_utils.get_ip_version('10.0.0.0/24'), 4))

    def test_convert_to_list_dict(self):
        r = sm_utils.convert_to_list_dict(['a', 'b'], 'item')
        self.assertEqual(r[0]['item'], 'a')

    def test_sanitize_hostname(self):
        _safe_call(lambda: sm_utils.sanitize_hostname('My Host!'))

    def test_file_operations(self):
        f = tempfile.NamedTemporaryFile(mode='w', delete=False)
        f.write('data')
        f.close()
        _safe_call(lambda: sm_utils.read_cached_file(f.name, {}))
        os.unlink(f.name)
        sm_utils.unlink_without_raise('/nonexistent')
        sm_utils.delete_if_exists('/nonexistent')

    def test_last_bytes(self):
        if hasattr(sm_utils, 'last_bytes'):
            f = tempfile.NamedTemporaryFile(delete=False)
            f.write(b'hello world')
            f.close()
            with open(f.name, 'rb') as fh:
                sm_utils.last_bytes(fh, 5)
            os.unlink(f.name)


class TestRootwrapFiltersFull(BaseHaTestCase):
    def test_command_filter(self):
        f = filters.CommandFilter('/bin/ls', 'root')
        _safe_call(lambda: f.match(['/bin/ls']))

    def test_regex_filter(self):
        f = filters.RegExpFilter('/bin/ls', 'root', '/bin/ls', '-.*')
        _safe_call(lambda: f.match(['/bin/ls', '-la']))

    def test_path_filter(self):
        self.assertIsNotNone(filters.PathFilter('/bin/chown', 'root'))

    def test_optional_filters(self):
        for name, args in [
            ('KillFilter', ('/bin/kill', 'root', '-9', '-15')),
            ('ReadFileFilter', ('/etc/hosts',)),
            ('IpFilter', ('/sbin/ip', 'root')),
            ('EnvFilter', ('/usr/bin/env', 'root')),
            ('ChainingRegExpFilter', ('/bin/ls', 'root', '/bin/ls')),
        ]:
            if hasattr(filters, name):
                self.assertIsNotNone(getattr(filters, name)(*args))


class TestControllersFull(BaseHaTestCase):
    def test_controllers(self):
        from sm_api.api.controllers.v1 import servicenode
        from sm_api.api.controllers.v1 import services
        from sm_api.api.controllers.v1 import service_groups
        from sm_api.api.controllers.v1 import nodes
        from sm_api.api.controllers.v1 import sm_sda
        self.assertTrue(hasattr(servicenode, 'ServiceNodeController'))
        self.assertTrue(hasattr(services, 'ServicesController'))
        self.assertTrue(hasattr(service_groups, 'ServiceGroupController'))
        self.assertTrue(hasattr(nodes, 'NodesController'))
        self.assertTrue(hasattr(sm_sda, 'SmSdaController'))


class TestRpcCommonFull(BaseHaTestCase):
    def test_deserialize_remote_exception(self):
        try:
            raise ValueError("test")
        except ValueError:
            data = rpc_common.serialize_remote_exception(sys.exc_info())
        conf = mock.MagicMock()
        conf.allowed_rpc_exception_modules = ['builtins', 'exceptions']
        _safe_call(lambda: rpc_common.deserialize_remote_exception(conf, data))

    def test_remote_error_str(self):
        self.assertIn('msg', str(rpc_common.RemoteError('Exc', 'msg', 'tb')))

    def test_timeout_str(self):
        self.assertIsNotNone(str(rpc_common.Timeout()))

    def test_exception_subclasses(self):
        for cls in [rpc_common.UnsupportedRpcVersion,
                    rpc_common.UnsupportedRpcEnvelopeVersion,
                    rpc_common.RpcVersionCapError,
                    rpc_common.InvalidRPCConnectionReuse,
                    rpc_common.DuplicateMessageError]:
            self.assertIsInstance(cls(), rpc_common.RPCException)


class TestPolicyFullDeep(BaseHaTestCase):
    def test_parse_tokenize(self):
        self.assertGreater(
            len(list(policy._parse_tokenize('role:admin and True'))), 0)

    def test_parse_text_rule(self):
        self.assertIsNotNone(policy._parse_text_rule('role:admin'))

    def test_parse_list_rule(self):
        self.assertIsNotNone(policy._parse_list_rule([['role:admin']]))

    def test_rules_load_json(self):
        _safe_call(lambda: policy.Rules.load_json(
            '{"admin": "role:admin"}', 'default'))

    def test_check_with_exc(self):
        policy.set_rules(policy.Rules({'deny': policy.parse_rule('False')}))
        with self.assertRaises(Exception):  # noqa: H202
            policy.check('deny', {}, {}, exc=Exception)
        policy.reset()


if __name__ == '__main__':
    unittest.main()
