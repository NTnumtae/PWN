## Binary Information
- `./fluff` 
```
└─$ ./fluff
fluff by ROP Emporium
x86_64

You know changing these strings means I have to rewrite my solutions...
> 
```
- `file` 
```└─$ file fluff
fluff: ELF 64-bit LSB executable, x86-64, version 1 (SYSV), dynamically linked, interpreter /lib64/ld-linux-x86-64.so.2, for GNU/Linux 3.2.0, BuildID[sha1]=2b14d9e5fb7a6bcac48b5304b5153fc679c3651c, not stripped
```
- `pwn checksec`
```
└─$ pwn checksec ./fluff
    Arch:       amd64-64-little
    RELRO:      Partial RELRO
    Stack:      No canary found     # Able to perform buffer overflow without leaking canary need.
    NX:         NX enabled          # Unable to execute the code from stack.
    PIE:        No PIE (0x400000)   # Binary's address not change.
    RUNPATH:    b'.'
    Stripped:   No
```
Like the previous challenge `write4` and `badchars`, this challenge need us to write the `"flag.txt"` string and called `print_file` with that string address as a first argument. But in this challenge we not have the explicit write instruction `mov` to do that any more. How can we do?

Let's see some new instructions using objdump.
- `objdump` shows us that we have `print_file` at plt because `<usefulFunction>` call it like before. The interesting things are we were given 3 new instructions.
```
0000000000400510 <print_file@plt>:

0000000000400628 <questionableGadgets>:
  400628:       d7                      xlat   BYTE PTR [rbx]
  400629:       c3                      ret
  40062a:       5a                      pop    rdx
  40062b:       59                      pop    rcx
  40062c:       48 81 c1 f2 3e 00 00    add    rcx,0x3ef2
  400633:       c4 e2 e8 f7 d9          bextr  rbx,rcx,rdx
  400638:       c3                      ret
  400639:       aa                      stos   BYTE PTR [rdi],al
  40063a:       c3                      ret
```
**xlat**
This instruction is Table Look-up Translation. `rbx` stores the base address of table, `al` stores the index of that table and after `xlat` was executed the specific byte at index store in `al` will be loaed into `al`.
For example:
```
0x404050: 'a', 'b', 'c', 'd', ...
mov rbx, 0x404050
mov al, 0x2
xlat ; al='b'=0x62
```
ref: https://www.felixcloutier.com/x86/xlat:xlatb

**bextr**
`bextr dest, srt, control`
This instruction is Bit Field Extract. It was used for extract data from `srt` and copy into `dest`. The start bit and length was specified by `control`. After copy to dest, the remain higher bit was set to 0.
`control` : LLSS => The data length to extract is 0xLL. The start bit in srt is at 0xSS bit.
For example:
```
mov rcx, 0xb6c972e5
mov rdx, 0x0c05 ; LEN=0x0c, START=0x05
bextr rax, rcx, rdx

; rcx: 0000000000000000000000000000000010110110110010010111001011100101 = 0xb6c972e5
;                                                     |----------|
;                                                           \
;                                                            \
;                                                             \
;                                                          |----------|     
; rax: 0000000000000000000000000000000000000000000000000000101110010111 = 0xb97
```
This can be represented in math notation: rax = (rcx>>0xLL)&0xFFF...

ref: https://stackoverflow.com/questions/70208751/how-does-the-bextr-instruction-in-x86-work

**stos**
This instruction is Store String. You might saw this in `rep stos` instructoin(rep is repeat).
Let's start to explain from `rep stos`.

```
RDI = Destination address
RAX/EAX/AX/AL = Value to be store
RCX = Loop counter

syntax:
rep stosq
rep stosd
rep stosw
rep stosb
```
In each iteration, it will do:
- Store `RAX/EAX/AX/AL` to the address where `RDI` point to.
- `RDI` will increase or decrease, depend on Direction Flag(DF), by size of stored value. It will increase if DF=0 and decrease if DF=1.
- `RCX` will decrease by 1. If it equal to zero the loop will stop.

Now, get back to `stos` without rep.
The point is it just not loop. It do only one time: Store value->Change destination. That's it.

ref: https://medium.com/re-exploit/x86-64-assembly-breakdown-rep-stos-in-2-examples-2344187a962e

## Exploit
The approach is as follow:
1. Find the strings in binary which contain `f`, `l`, `a`, `g`, `.`, `t`, `x`.
2. `bextr` to set rbx to the base address of those strings.
3. `xlat` to put the needed character into `al`.
4. `stos` to write that character stored in `al` to `bss`.
5. Call `print_file`.
Note: There is no gadget to set `rax|eax|ax|al` for specify the index, but there is `mov eax, 0; pop rbp; ret` so I search for the string that start with `f`, `l`, `a`, `g`, `.`, `t` or `x`.
Note: I've try to done this one character at a time but it not worked because the payload exceeded `0x200` so the exploitation was not completed. As you can see, the `pwnme` read only 0x200.

![fail](./images/fail.png)

![pwnme](./images/pwnme.png)

So I do this instead to reduce the payload length:
1. Write `flag.`=> `bss: "flag."`
2. Write `ttt` => `bss: "flag.ttt"`
3. Fix the middle `t` to `x` => `bss: "flag.txt"` 
4. Call `print_file`.

After the program execute, it would go like this:

![f](./images/f.png)

![l](./images/l.png)

![a](./images/a.png)

![g](./images/g.png)

![dot](./images/dot.png)

![t1](./images/t1.png)

![t2](./images/t2.png)

![t3](./images/t3.png)

![x](./images/x.png)

Pheww, finally we got the flag.

![result](./images/result.png)