import sys,os
import json
def hello(n):
  print("hello "+n)
def add(a,b):
    return a+b
def build_report(name,age,items):
  s="Report for "+name+" who is "+str(age)+" years old and owns these items: "+str(items)+" end of report"
  return s
hello("world")
x=add(5,3)
print(x)
print(build_report("Alice",30,["book","pen","laptop"]))
