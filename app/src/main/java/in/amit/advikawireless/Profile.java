package in.amit.advikawireless;
import android.bluetooth.*;
public final class Profile implements BluetoothProfile.ServiceListener{
    final Main m;
    public Profile(Main activity){m=activity;}
    @Override public void onServiceConnected(int profile,BluetoothProfile proxy){
        if(profile!=BluetoothProfile.HID_DEVICE)return;
        if(m.state!=2){try{if(m.adapter!=null)m.adapter.closeProfileProxy(profile,proxy);}catch(RuntimeException ignored){}return;}
        m.hid=(BluetoothHidDevice)proxy;m.register();
    }
    @Override public void onServiceDisconnected(int profile){
        if(profile!=BluetoothProfile.HID_DEVICE)return;
        m.hid=null;m.host=null;m.registered=false;m.state=0;
    }
}
