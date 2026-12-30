"""Standard USB HID usage codes carried over Android's classic HID device profile."""
from pathlib import Path
# ID 1: 8-byte keyboard report, including modifiers and reserved byte.
# ID 2: two-byte consumer-control usage, little endian.
DESCRIPTOR=bytes.fromhex('05 01 09 06 A1 01 85 01 05 07 19 E0 29 E7 15 00 25 01 75 01 95 08 81 02 95 01 75 08 81 03 95 06 75 08 15 00 25 65 05 07 19 00 29 65 81 00 C0 05 0C 09 01 A1 01 85 02 15 00 26 FF 03 19 00 2A FF 03 75 10 95 01 81 00 C0')
KBD={19:0x52,20:0x51,21:0x50,22:0x4f,23:0x28,4:0x29}
CONSUMER={24:0xe9,25:0xea,26:0x30,164:0xe2,85:0xcd,3:0x223,82:0x40,178:0x1b0}
REPORTS={k:(1,bytes([0,0,u,0,0,0,0,0])) for k,u in KBD.items()}
REPORTS.update({k:(2,u.to_bytes(2,'little')) for k,u in CONSUMER.items()})
def java():
    def ba(b):return 'new byte[]{'+','.join(str(x if x<128 else x-256) for x in b)+'}'
    a=['package in.amit.advikawireless;','import android.bluetooth.*;',
       'final class HidCodes {','    static final byte[] DESCRIPTOR = '+ba(DESCRIPTOR)+';',
       '    static boolean send(BluetoothHidDevice hid,BluetoothDevice host,int code,boolean reportMode) {',
       '        if(hid==null||host==null)return false;',
       '        int id; byte[] pressed;',
       '        switch(code){']
    for code,(id,data) in sorted(REPORTS.items()):a.append(f'            case {code}: id={id}; pressed={ba(data)}; break;')
    a+=['            default:return false;','        }','        if(!reportMode){if(id!=1)return false;id=0;}',
        '        boolean ok=hid.sendReport(host,id,pressed);','        boolean released=hid.sendReport(host,id,new byte[pressed.length]);',
        '        return ok&&released;','    }','}']
    return '\n'.join(a)+'\n'
if __name__=='__main__':Path('app/src/main/java/in/amit/advikawireless/HidCodes.java').write_text(java())
