## Binary Information
- `./pivot32` print an suspicious address and read input two times.
```
└─$ ./pivot32
pivot by ROP Emporium
x86

Call ret2win() from libpivot
The Old Gods kindly bestow upon you a place to pivot: 0xf7cd0f10
Send a ROP chain now and it will land there
> AAAA  
Thank you!

Now please send your stack smash
> BBBB
Thank you!

Exiting
```
- `file` 
```
└─$ file pivot32      
pivot32: ELF 32-bit LSB executable, Intel i386, version 1 (SYSV), dynamically linked, interpreter /lib/ld-linux.so.2, for GNU/Linux 3.2.0, BuildID[sha1]=0c3486910b643fccda05edba0fd6529cfef16803, not stripped
```
- `pwn checksec`
```
└─$ pwn checksec ./pivot32
    Arch:       i386-32-little
    RELRO:      Partial RELRO
    Stack:      No canary found
    NX:         NX enabled
    PIE:        No PIE (0x8048000)
    RUNPATH:    b'.'
    Stripped:   No
```
First, let's take a look at function in `./pivot32`
- `ghidra` 
`main` does:
- Allocate memory with size of `0x1000000` via malloc. 
- Store the return address in `ptr`.
- Call `pwnme` with `ptr+0xffff00` as a first argument.

![main](./images/main.png)

`pwnme` does:
- Print the value of `param_1` which is `ptr+0xffff00` which we saw when run the program. 
- `read(0, param_1, 0x100)` with size of `0x100` and place the data to that address.
- `read(0, local_2c, 0x38)` with size of `0x38` and place the data to local buffer.

![pwnme](./images/pwnme.png)

Let's take a look at interesting component using objdump.
- `objdump` show us a `foothold_function@plt` because it was called by `<uselessFunction>` but it was not executed in the normal execution so the got entry of this function would store the address of plt stub instead of real function address in libc.

Here is a got entry right before the program end.

![normal_got](./images/normal_got.png)

This binary also contains the gadget for pivot. We have to do pivot because the stack doesn't have enough space for the payload to work until the end of execution and get the flag.

```
08048520 <foothold_function@plt>:

0804882c <usefulGadgets>:
 804882c:       58                      pop    eax
 804882d:       c3                      ret
 804882e:       94                      xchg   esp,eax
 804882f:       c3                      ret
```

- The challenge instruction told us that given libc contains `ret2win` function. Here is the offset.
```
└─$ readelf -sW ./libpivot32.so | grep "ret2win"                
    18: 00000974   164 FUNC    GLOBAL DEFAULT   12 ret2win

└─$ readelf -sW ./libpivot32.so | grep "foothold_function"
    10: 0000077d    43 FUNC    GLOBAL DEFAULT   12 foothold_function
```

## Exploit
The goal is to call `ret2win` function from libc. We have to leak libc address via `foothold_function` address then calculate relative offset to reach `ret2win`.

To do that this is the step:
First pivot.
1. Call `foothold_function` to update got entry to make it store the address of libc.
2. Leak `foothold_function` function address by called `puts(foothold_function@got)`. Calculate `ret2win` function address.
3. Return to `main` so we can do another pivot and rop.
Second pivot.
4. Call `ret2win` to get the flag.

This is step by step of what exploit payload do.

1. GOT entry updated.

![got update](./images/got_update.png)

2. Leak `foothold_function` and calculate `ret2win` function address. Then return to `main` to do another pivot an drop.

![leak](./images/leak.png)

3. Call `ret2win` and here is the result.

![result](./images/result.png)