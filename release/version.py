#!/usr/bin/env python

""" Calculates version64 value for semver string """

import os
import sys


def int2bin(tag: int, length) -> str:
    """ Converts integer to binary string """
    return format(tag, f"0{length}b")


def version_to_binary(version: str, lengths=[9, 8, 16, 31]) -> str:
    """
    Converts semver to version64 binary string

    For example:
    1.0.1.0 => 000000001 00000000 0000000000000001 0000000000000000000000000000000

    """
    version64_binary = ""
    for i, v in enumerate(version.split('.')):
        version64_binary += int2bin(int(v), lengths[i])

    return version64_binary


def binary_to_decimal(binary: str) -> int:
    """ Converts binary string to integer """
    return int(binary, 2)


def decimal_to_binary(value: int, length=64) -> str:
    """ Converts integer to a zero-padded binary string """
    return int2bin(value, length)


def binary_to_version(binary: str, lengths=[9, 8, 16, 31]) -> tuple:
    """ Converts a version64 binary string back into a (major, minor, revision, build) tuple """
    parts = []
    offset = 0
    for length in lengths:
        parts.append(binary_to_decimal(binary[offset:offset + length]))
        offset += length
    return tuple(parts)


def decimal_to_version(value: int, lengths=[9, 8, 16, 31]) -> tuple:
    """ Converts a version64 integer into a (major, minor, revision, build) tuple """
    return binary_to_version(decimal_to_binary(value, sum(lengths)), lengths)


def version_to_decimal(version: str, lengths=[9, 8, 16, 31]) -> int:
    """ Converts semver string directly into a version64 integer """
    return binary_to_decimal(version_to_binary(version, lengths))


def usage():
    print("Please provide semver string as argument!")
    print("Example: ./version.py 1.0.1.0")
    sys.exit(1)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        usage()

    arg = sys.argv[1]
    if '.' in arg:
        print(f"Version:  ", arg)
        binary = version_to_binary(arg)
        print(f"Binary:   ", binary)
        print(f"Version64:", binary_to_decimal(binary))
    else:
        value = int(arg)
        version = decimal_to_version(value)
        print(f"Version64:", value)
        print(f"Version:  ", '.'.join(str(v) for v in version))
