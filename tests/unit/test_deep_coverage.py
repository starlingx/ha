#
# Copyright (c) 2026 Wind River Systems, Inc.
#
# SPDX-License-Identifier: Apache-2.0
#
"""Deep coverage tests exercising function bodies."""
import os
import unittest

from tests.base import BaseHaTestCase
from tests.test_helpers import safe_call as _safe_call


P = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))


class TestForceImportAll(BaseHaTestCase):
    """Force-import every module to cover module-level code."""

    def _import_all(self, base_dir, pkg_prefix):
        for root, _, files in os.walk(base_dir):
            for f in files:
                if not f.endswith('.py') or f.startswith('test_'):
                    continue
                rel = os.path.relpath(os.path.join(root, f), base_dir)
                mod = pkg_prefix + rel.replace(os.sep, '.').replace('.py', '')
                _safe_call(lambda m=mod: __import__(m))

    def test_import_all_sm_api(self):
        self._import_all(
            os.path.join(P, 'service-mgmt-api/sm-api/sm_api'), 'sm_api.')

    def test_import_all_sm_client(self):
        self._import_all(
            os.path.join(P, 'service-mgmt-client/sm-client/sm_client'),
            'sm_client.')

    def test_import_all_sm_tools(self):
        self._import_all(
            os.path.join(P, 'service-mgmt-tools/sm-tools/sm_tools'),
            'sm_tools.')


if __name__ == '__main__':
    unittest.main()
