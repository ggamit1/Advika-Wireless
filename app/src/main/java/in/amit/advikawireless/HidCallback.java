package in.amit.advikawireless;
import android.bluetooth.*;
public final class HidCallback extends BluetoothHidDevice.Callback{
    final Main m;
    public HidCallback(Main activity){m=activity;}
    @Override public void onAppStatusChanged(BluetoothDevice device,boolean registered){
        m.registered=registered;
        if(registered){if(device!=null)m.lastHost=device;m.state=m.host==null?3:5;}
        else{m.host=null;m.state=0;}
    }
    @Override public void onConnectionStateChanged(BluetoothDevice device,int state){
        if(state==BluetoothProfile.STATE_CONNECTED){m.host=device;m.lastHost=device;m.reportMode=true;m.state=5;}
        else if(state==BluetoothProfile.STATE_CONNECTING)m.state=4;
        else if(state==BluetoothProfile.STATE_DISCONNECTED){m.host=null;m.state=m.registered?3:0;}
    }
    @Override public void onSetProtocol(BluetoothDevice device,byte protocol){m.reportMode=protocol!=0;}
    @Override public void onGetReport(BluetoothDevice device,byte type,byte id,int size){
        try{
            if(m.hid!=null&&(id==1||id==0||id==2))m.hid.replyReport(device,type,id,new byte[id==2?2:8]);
        }catch(RuntimeException ignored){}
    }
    @Override public void onVirtualCableUnplug(BluetoothDevice device){m.host=null;m.lastHost=null;m.state=m.registered?3:0;}
}
