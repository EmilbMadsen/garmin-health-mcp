"""Check private cache permissions with native semantics on each platform."""

import os
import stat
from pathlib import Path


def assert_private(path: Path) -> None:
    if os.name != "nt":
        assert stat.S_IMODE(path.stat().st_mode) == (0o700 if path.is_dir() else 0o600)
        return

    import win32security as security  # type: ignore[import-untyped]

    info = security.OWNER_SECURITY_INFORMATION | security.DACL_SECURITY_INFORMATION
    descriptor = security.GetFileSecurity(str(path), info)
    acl = descriptor.GetSecurityDescriptorDacl()
    assert acl is not None and acl.GetAceCount() > 0
    allowed = {
        security.ConvertSidToStringSid(descriptor.GetSecurityDescriptorOwner()),
        "S-1-3-0",  # Creator Owner
        "S-1-3-4",  # Owner Rights
        "S-1-5-18",  # Local System
        "S-1-5-32-544",  # Administrators
    }
    for index in range(acl.GetAceCount()):
        header, _, trustee = acl.GetAce(index)
        if header[0] == security.ACCESS_ALLOWED_ACE_TYPE:
            assert security.ConvertSidToStringSid(trustee) in allowed
