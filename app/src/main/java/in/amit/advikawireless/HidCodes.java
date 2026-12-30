package in.amit.advikawireless;
import android.bluetooth.*;
final class HidCodes {
    static final byte[] DESCRIPTOR = new byte[]{5,1,9,6,-95,1,-123,1,5,7,25,-32,41,-25,21,0,37,1,117,1,-107,8,-127,2,-107,1,117,8,-127,3,-107,6,117,8,21,0,37,101,5,7,25,0,41,101,-127,0,-64,5,12,9,1,-95,1,-123,2,21,0,38,-1,3,25,0,42,-1,3,117,16,-107,1,-127,0,-64};
    static boolean send(BluetoothHidDevice hid,BluetoothDevice host,int code,boolean reportMode) {
        if(hid==null||host==null)return false;
        int id; byte[] pressed;
        switch(code){
            case 3: id=2; pressed=new byte[]{35,2}; break;
            case 4: id=1; pressed=new byte[]{0,0,41,0,0,0,0,0}; break;
            case 19: id=1; pressed=new byte[]{0,0,82,0,0,0,0,0}; break;
            case 20: id=1; pressed=new byte[]{0,0,81,0,0,0,0,0}; break;
            case 21: id=1; pressed=new byte[]{0,0,80,0,0,0,0,0}; break;
            case 22: id=1; pressed=new byte[]{0,0,79,0,0,0,0,0}; break;
            case 23: id=1; pressed=new byte[]{0,0,40,0,0,0,0,0}; break;
            case 24: id=2; pressed=new byte[]{-23,0}; break;
            case 25: id=2; pressed=new byte[]{-22,0}; break;
            case 26: id=2; pressed=new byte[]{48,0}; break;
            case 82: id=2; pressed=new byte[]{64,0}; break;
            case 85: id=2; pressed=new byte[]{-51,0}; break;
            case 164: id=2; pressed=new byte[]{-30,0}; break;
            case 178: id=2; pressed=new byte[]{-80,1}; break;
            default:return false;
        }
        if(!reportMode){if(id!=1)return false;id=0;}
        boolean ok=hid.sendReport(host,id,pressed);
        boolean released=hid.sendReport(host,id,new byte[pressed.length]);
        return ok&&released;
    }
}
