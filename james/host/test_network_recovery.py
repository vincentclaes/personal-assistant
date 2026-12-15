import json
import runpy
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch


class NetworkRecoveryTest(unittest.TestCase):
    def run_check(self):
        runpy.run_path(str(Path(__file__).with_name("james-network-recover")))

    @patch("subprocess.run")
    @patch("subprocess.check_output")
    def test_healthy_or_initializing_connection_is_untouched(self, query, recover):
        for state in ("configured", "configuring", "pending", "unmanaged"):
            query.return_value = json.dumps({"SetupState": state})
            self.run_check()
        query.assert_called_with(
            ["/usr/bin/networkctl", "--json=short", "status", "ens5"],
            text=True,
        )
        recover.assert_not_called()

    @patch("subprocess.run")
    @patch("subprocess.check_output", return_value='{"SetupState":"failed"}')
    def test_failed_connection_is_reconfigured(self, query, recover):
        self.run_check()
        recover.assert_called_once_with(
            ["/usr/bin/networkctl", "reconfigure", "ens5"],
            check=True,
        )

    @patch("subprocess.run")
    @patch("subprocess.check_output")
    def test_unknown_status_does_not_change_network(self, query, recover):
        for output in ("not JSON", "{}"):
            query.return_value = output
            with self.assertRaises((ValueError, KeyError)):
                self.run_check()
        query.side_effect = subprocess.CalledProcessError(1, "networkctl")
        with self.assertRaises(subprocess.CalledProcessError):
            self.run_check()
        recover.assert_not_called()


if __name__ == "__main__":
    unittest.main()
