from functions.run_python_file import run_python_file

def run_tests():
    print('--- main.py ---')
    print("STDOUT:")
    print(run_python_file("calculator", "main.py"))
    print()

    print('--- main.py ---')
    print("STDOUT:")
    print(run_python_file("calculator", "main.py", ["3 + 5"]))
    print()

    print('--- tests.py ---')
    print("STDOUT:")
    print(run_python_file("calculator", "tests.py"))
    print()

    print('--- ../main.py ---')
    print("STDOUT:")
    print(run_python_file("calculator", "../main.py"))
    print()

    print('--- nonexistent.py ---')
    print("STDOUT:")
    print(run_python_file("calculator", "nonexistent.py"))
    print()

    print('--- lorem.txt ---')
    print("STDOUT:")
    print(run_python_file("calculator", "lorem.txt"))
    print()


if __name__ == "__main__":
    run_tests()

