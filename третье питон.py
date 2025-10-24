n = int(input("Введите количество элементов: "))
sequence = []
print("Введите элементы последовательности:")
for i in range(n):
    element = float(input(f"x[{i+1}]: "))
    sequence.append(element)


p = float(input("Введите значение p: "))

sum_greater = 0
count = 0

for element in sequence:
    if element > p:
        sum_greater += element
        count += 1

print("Результаты:")
print(f"Последовательность: {sequence}")
print(f"Элементы > {p}: {[x for x in sequence if x > p]}")
print(f"Количество элементов > {p}: {count}")
print(f"Сумма элементов > {p}: {sum_greater}")