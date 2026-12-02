from p1_Vincente_Williams import rnd_gen
from itertools import islice, filterfalse
from functools import reduce
def gen_rndtup(m):
   rng=rnd_gen(1,-1)
   while True:
      a = next(rng)%m
      b = next(rng)%m
      if a < b:
        yield (a,b)
      else:
        yield (b,a)


def main():
   testrng = gen_rndtup(10)
   print(next(testrng))
   print(next(testrng))
   print(next(testrng))
   print("Part B")
   filters=filterfalse(lambda tup:sum(tup)<6,testrng)
   slices =islice(filters,8)
   for i in slices:
      print(i)
   print("Part C")
   rng1=rnd_gen(1,-1)
   rng2=rnd_gen(2,-1)
   zips=zip(rng1,rng2)
   genexpress=((i[0]%101 , i[1]%101) for i in zips if (i[0]%101 <= i[1]%101))
   for i in islice(genexpress,8):
      print(i)
   print("Part D")
   rng3=rnd_gen(1,-1)
   rng3mapped=map(lambda i:i%101,rng3)
   filters2=filter(lambda i: i%13 == 0 and i>0,rng3mapped)
   for i in islice(filters2,10):
      print(i)
   print("Part E")
   rng4=gen_rndtup(10)
   filter3=filter(lambda i: i[0]+i[1] >= 5,rng4)
   slices2=islice(filter3,10)
   reduce1=reduce(lambda a,b: (a[0] + b[0] , a[1] + b[1]),slices2)
   print(reduce1)






if __name__ == "__main__":
    main()