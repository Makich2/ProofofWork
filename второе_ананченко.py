import math
suma = 0
x = float(input("Введите x: "))
for k in range(2,11):
  suma = suma + (((x+1)*k)/(math.factorial(k+1)))*math.cos(k*x)
print(suma)