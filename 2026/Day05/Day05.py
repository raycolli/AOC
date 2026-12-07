with open("input.txt") as f:
    buttons = f.readline().strip()[1:-1].split("] [")


def press(number: int, button: str) -> int:
    if "*" in button:
        result = int(button[1:]) * number
    elif "/" in button:
        result = number // int(button[1:])
    elif "->" in button:
        replacement = button.split("->")
        if replacement[0] in str(number):
            result = int(str(number).replace(replacement[0], replacement[1]))
        else:
            result = number
    elif button == "oct":
        result = int(oct(number)[2:])
    elif button == "bksp":
        result = number // 10
    else:
        result = number * 10 + int(button)

    if result < 10000:
        return result
    else:
        return number


numbers_to_try = {0}
visited = set()
results = set()
new_numbers = {0}


while len(new_numbers) > 0:
    new_numbers = set()
    for number in numbers_to_try:
        for button in buttons:
            result = press(number, button)
            if result not in results:
                results.add(result)
                new_numbers.add(result)
    numbers_to_try = new_numbers


print(f"Part 2: {sum(results)}")