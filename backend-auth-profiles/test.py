class A():
    a = "10"

a = A()
b = A()
print(a.a)
A.a = "20"
print(a.a)
print(b.a)
