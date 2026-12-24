"""Strict address-set equality. This module never creates or relaxes a firewall rule."""
import argparse
import ipaddress
import json
from pathlib import PureWindowsPath
import sys

FIXED = {
    "IPv4": ["0.0.0.0/2", "64.0.0.0/3", "96.0.0.0/4", "112.0.0.0/5",
             "120.0.0.0/6", "124.0.0.0/7", "126.0.0.0/8", "128.0.0.0/1"],
    "IPv6": ["::/1", "8000::/1"],
}

def covered(family, values):
    """Accept only explicit addresses, subnets or ranges in this family."""
    if family not in FIXED or not isinstance(values, list) or not values or len(values) > 64:
        return False
    v = 4 if family == "IPv4" else 6
    parsed = []
    try:
        for token in values:
            if not isinstance(token, str) or not token or token != token.strip() or "%" in token:
                return False
            if "-" in token:
                if token.count("-") != 1:
                    return False
                a, b = (ipaddress.ip_address(x) for x in token.split("-"))
                if a.version != v or b.version != v or a > b:
                    return False
                parsed.extend(ipaddress.summarize_address_range(a, b))
            else:
                net = ipaddress.ip_network(token, strict=True)
                if net.version != v:
                    return False
                parsed.append(net)
        return list(ipaddress.collapse_addresses(parsed)) == list(ipaddress.collapse_addresses(
            [ipaddress.ip_network(x) for x in FIXED[family]]))
    except (TypeError, ValueError):
        return False

def profile_all(value):
    if not isinstance(value, str):
        return False
    if value == "Any":
        return True
    return sorted(x.strip() for x in value.split(",")) == ["Domain", "Private", "Public"]

def winpath_equal(got, expected):
    if not isinstance(got, str) or not isinstance(expected, str):
        return False
    p, q = PureWindowsPath(got), PureWindowsPath(expected)
    return p.is_absolute() and q.is_absolute() and ".." not in p.parts and p == q

def verify_receipt(receipt, expected_programs):
    """Both executed network programs, both families, identical coverage and unique rules."""
    try:
        if receipt["activeProfilesAllEnabled"] is not True or receipt["checkedFamilyRules"] != 4:
            return False
        programs = receipt["programs"]
        if not isinstance(programs, list) or len(programs) != 2 or len(expected_programs) != 2:
            return False
        names = set()
        for item, expected in zip(programs, expected_programs):
            if not winpath_equal(item["path"], expected):
                return False
            families = item["families"]
            if not isinstance(families, list) or [f["family"] for f in families] != ["IPv4", "IPv6"]:
                return False
            for f in families:
                if (not winpath_equal(f["path"], expected) or f["action"] != "Block" or
                    f["direction"] != "Outbound" or f["enabled"] != "True" or
                    not profile_all(f["profile"]) or f["coverageMatched"] is not True or
                    not covered(f["family"], f["remote"]) or
                    not isinstance(f["name"], str) or not f["name"] or f["name"] in names):
                    return False
                names.add(f["name"])
        return len(names) == 4
    except (KeyError, TypeError, AttributeError, ValueError):
        return False

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--family", choices=("IPv4","IPv6"), required=True)
    a = p.parse_args()
    try:
        values = json.loads(sys.stdin.read())
        ok = covered(a.family, values)
    except (ValueError, UnicodeError):
        ok = False
    # Do not emit arbitrary readback values.
    print("ADDRESS_SET_MATCH" if ok else "ADDRESS_SET_MISMATCH")
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
