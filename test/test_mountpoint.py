from unittest import mock

from testinfra.modules.mountpoint import LinuxMountPoint


def test_linux_mountpoint_decodes_octal_escapes():
    line = r"//nas/My\040Share /mnt/My\040Share cifs rw,prefixpath=a\040b\054c 0 0"
    with mock.patch.object(LinuxMountPoint, "check_output", return_value=line):
        mount = LinuxMountPoint("/mnt/My Share")
        assert mount.exists
        assert mount.device == "//nas/My Share"
        assert mount.options == ["rw", "prefixpath=a b,c"]
