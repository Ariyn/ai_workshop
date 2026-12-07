# /// script
# requires-python = ">=3.10"
# dependencies = ["py7zr==1.1.4"]
# ///
"""Read a workshop answer from a password-protected 7z archive."""

import argparse
import getpass
import json
import lzma
import os
import struct
import sys
from pathlib import Path

from py7zr import SevenZipFile
from py7zr.exceptions import ArchiveError
from py7zr.io import BytesIOFactory


PASSWORD_ENV = "WORKSHOP_ANSWER_PASSWORD"
MAX_ANSWER_BYTES = 64 * 1024


def read_password(from_stdin: bool) -> str:
    if from_stdin:
        password = sys.stdin.readline().rstrip("\r\n")
    else:
        password = os.environ.get(PASSWORD_ENV)
        if password is None and sys.stdin.isatty():
            password = getpass.getpass("정답지 비밀번호: ")

    if not password:
        raise ValueError(f"비밀번호가 필요합니다. {PASSWORD_ENV}를 설정하거나 터미널에서 입력하세요.")
    return password


def unpack_answer(path: Path, password: str) -> dict[str, object]:
    factory = BytesIOFactory(limit=MAX_ANSWER_BYTES + 1)
    with SevenZipFile(path, mode="r", password=password, max_extract_size=MAX_ANSWER_BYTES) as archive:
        # The password flag can also be set when opening an unencrypted archive.
        if "7zAES" not in archive.archiveinfo().method_names:
            raise ValueError("비밀번호로 암호화된 7z 압축 파일이어야 합니다.")

        entries = archive.list()
        if len(entries) != 1:
            raise ValueError("압축 파일 루트에 정답 JSON 파일 하나를 넣어 주세요.")
        entry = entries[0]
        name = entry.filename
        if not entry.is_file or not name.lower().endswith(".json") or any(char in name for char in "/\\:"):
            raise ValueError("압축 파일 루트에 정답 JSON 파일 하나를 넣어 주세요.")
        if not 0 < entry.uncompressed <= MAX_ANSWER_BYTES:
            raise ValueError("정답 JSON은 비어 있지 않은 64 KiB 이하의 파일이어야 합니다.")

        archive.extract(targets=[name], factory=factory)

    extracted = factory.get(name)
    extracted.seek(0)
    answer = json.loads(extracted.read())
    if not isinstance(answer, dict):
        raise ValueError("정답 JSON의 최상위 값은 객체여야 합니다.")
    return answer


def main() -> None:
    parser = argparse.ArgumentParser(description="암호화된 7z 워크샵 정답지를 읽습니다.")
    parser.add_argument("archive", type=Path, help="정답 JSON 하나를 담은 암호화된 7z 파일")
    parser.add_argument("--password-stdin", action="store_true", help="표준 입력의 첫 줄에서 비밀번호 읽기")
    args = parser.parse_args()

    try:
        password = read_password(args.password_stdin)
        answer = unpack_answer(args.archive, password)
    except (ArchiveError, EOFError, TypeError, lzma.LZMAError, struct.error):
        sys.exit("정답지를 열 수 없습니다. 비밀번호와 7z 파일을 확인해 주세요.")
    except (OSError, ValueError) as error:
        sys.exit(f"정답지 조회에 실패했습니다. {error}")

    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(answer, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
