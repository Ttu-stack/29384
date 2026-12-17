set pagination off
set confirm off
set architecture arm
target remote :1234
hbreak *0x7345c
hbreak *0x7360c
continue
printf "HIT\n"
info registers
bt
detach
quit
