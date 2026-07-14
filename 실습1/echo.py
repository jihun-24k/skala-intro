import re


def validate_password(password):
    errors = []

    if not re.search(r"[a-z]", password):
        errors.append("영문 소문자가 최소 하나 필요합니다.")

    if not re.search(r"[A-Z]", password):
        errors.append("영문 대문자가 최소 하나 필요합니다.")

    if not re.search(r"[0-9]", password):
        errors.append("숫자가 최소 하나 필요합니다.")

    if not re.search(r"[^A-Za-z0-9]", password):
        errors.append("기호가 최소 하나 필요합니다.")

    return errors


while True:
    password = input("비밀번호를 입력하세요(!quit 입력 시 종료): ")

    if password == "!quit":
        print("프로그램을 종료합니다.")
        break

    errors = validate_password(password)

    if errors:
        print("규칙에 적합하지 않은 비밀번호입니다.")

        for error in errors:
            print("-", error)
    else:
        print("규칙에 적합한 비밀번호입니다.")