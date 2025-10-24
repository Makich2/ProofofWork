import math

x = float(input("Введите x: "))
y = float(input("Введите y: "))
a = float(input("Введите a: "))
b = float(input("Введите b: "))

F = math.exp(-(x**2 + y**2)) * (math.cos(x/a) - math.sin(y/b)) / (math.cos(y/a)**2 + math.sin(x/b)**2)

print(F)