## Binary information
- `file`
```
└─$ file split32      
split32: ELF 32-bit LSB executable, Intel i386, version 1 (SYSV), dynamically linked, interpreter /lib/ld-linux.so.2, for GNU/Linux 3.2.0, BuildID[sha1]=76cb700a2ac0484fb4fa83171a17689b37b9ee8d, not stripped
``` 
- `pwn checksec`
```
└─$ pwn checksec split32 
    Arch:       i386-32-little
    RELRO:      Partial RELRO
    Stack:      No canary found
    NX:         NX enabled
    PIE:        No PIE (0x8048000)
    Stripped:   No
```
From `objdump -d -M intel`, in `<usefulFunction>`. There is call to `<system@plt>` which means there is a plt entry for system().

```
└─$ objdump -d -M intel ./split32

080483e0 <system@plt>:
 80483e0:       ff 25 18 a0 04 08       jmp    DWORD PTR ds:0x804a018
 80483e6:       68 18 00 00 00          push   0x18
 80483eb:       e9 b0 ff ff ff          jmp    80483a0 <.plt>

0804860c <usefulFunction>:
 804860c:       55                      push   ebp
 804860d:       89 e5                   mov    ebp,esp
 804860f:       83 ec 08                sub    esp,0x8
 8048612:       83 ec 0c                sub    esp,0xc
 8048615:       68 0e 87 04 08          push   0x804870e
 804861a:       e8 c1 fd ff ff          call   80483e0 <system@plt>
 804861f:       83 c4 10                add    esp,0x10
 8048622:       90                      nop
 8048623:       c9                      leave
 8048624:       c3                      ret
```
From the challenge instruction, it stated that there is string `/bin/cat flag.txt` some where in binary. To confirm this we run `strings` as follow.

```
└─$ strings ./split32 
...
/bin/cat flag.txt
...
``` 
Let's see in `gdb` to find where this strings really is in the binary.

```
pwndbg> search "/bin/cat"

split32        0x804a030 '/bin/cat flag.txt'
```
Now we already know the important component:
- `0x080483e0`: system@plt
- `0x0804a030`: '/bin/cat/ flag.txt'
- `44 bytes` to reach `saved eip`

## Exploit
We have to set the address of strings `/bin/cat flat.txt` as an argument for system.
Here is how stack looks like after send payload.

![result](./images/stack.jpg)

The result is as follow:

![result](./images/result.png)
