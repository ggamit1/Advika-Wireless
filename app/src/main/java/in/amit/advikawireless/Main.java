package in.amit.advikawireless;
import android.app.Activity;
import android.bluetooth.*;
import android.content.Intent;
import android.hardware.ConsumerIrManager;
import android.os.Bundle;
import android.view.KeyEvent;
import android.webkit.*;
import java.io.*;
import java.util.Scanner;
import java.util.concurrent.ConcurrentLinkedQueue;

public final class Main extends Activity implements Runnable {
    WebView panel;
    final ConcurrentLinkedQueue<String> queue=new ConcurrentLinkedQueue<>();
    volatile BluetoothAdapter adapter;
    volatile BluetoothHidDevice hid;
    volatile BluetoothDevice host,lastHost;
    volatile boolean registered,reportMode=true;
    volatile int state=0;
    static final String CONNECT="android.permission.BLUETOOTH_CONNECT";
    static final String ADVERTISE="android.permission.BLUETOOTH_ADVERTISE";
    @Override public void onCreate(Bundle saved){
        super.onCreate(saved);
        panel=new WebView(this);
        WebSettings s=panel.getSettings();s.setJavaScriptEnabled(true);s.setDomStorageEnabled(true);
        s.setAllowFileAccess(false);s.setAllowContentAccess(false);
        panel.addJavascriptInterface(this,"AdvikaNative");setContentView(panel);
        try(Scanner f=new Scanner(getAssets().open("remote.html"),"UTF-8")){
            panel.loadDataWithBaseURL("https://advika.local/",f.useDelimiter("\\A").next(),"text/html","UTF-8",null);
        }catch(IOException e){throw new IllegalStateException(e);}
    }
    @JavascriptInterface public void tap(){post("tap");}
    @JavascriptInterface public void enableBluetooth(){post("enable");}
    @JavascriptInterface public void discoverBluetooth(){post("discover");}
    @JavascriptInterface public void reconnectBluetooth(){post("reconnect");}
    @JavascriptInterface public void stopBluetooth(){post("stop");}
    @JavascriptInterface public int btStatus(){return state;}
    public void post(String task){queue.add(task);panel.post(this);}
    @Override public void run(){
        String task=queue.poll();if(task==null)return;
        switch(task){
            case "tap": panel.performHapticFeedback(android.view.HapticFeedbackConstants.VIRTUAL_KEY); break;
            case "enable": initBt();break;
            case "discover": discover();break;
            case "reconnect": reconnect();break;
            case "stop": stop();break;
        }
    }
    public boolean permissions(){
        return checkSelfPermission(CONNECT)==0 && checkSelfPermission(ADVERTISE)==0;
    }
    public void initBt(){
        try{
            if(!permissions()){state=1;requestPermissions(new String[]{CONNECT,ADVERTISE},701);return;}
            adapter=BluetoothAdapter.getDefaultAdapter();
            if(adapter==null){state=6;return;}
            if(!adapter.isEnabled()){state=7;startActivityForResult(new Intent(BluetoothAdapter.ACTION_REQUEST_ENABLE),702);return;}
            if(registered){state=host==null?3:5;return;}
            state=2;
            if(hid!=null){register();return;}
            if(!adapter.getProfileProxy(this,new Profile(this),BluetoothProfile.HID_DEVICE))state=6;
        }catch(RuntimeException e){state=6;}
    }
    @Override public void onRequestPermissionsResult(int code,String[] permissions,int[] results){
        super.onRequestPermissionsResult(code,permissions,results);
        if(code==701){if(permissions())initBt();else state=1;}
    }
    @Override public void onActivityResult(int code,int result,Intent data){
        super.onActivityResult(code,result,data);
        if(code==702 && result==RESULT_OK)initBt();
    }
    public void register(){
        try{
            if(hid==null){state=6;return;}
            BluetoothHidDeviceAppSdpSettings sdp=new BluetoothHidDeviceAppSdpSettings("Advika Wireless Remote","TV keyboard and media remote","Advika",(byte)0x40,HidCodes.DESCRIPTOR);
            reportMode=true;
            if(!hid.registerApp(sdp,null,null,getMainExecutor(),new HidCallback(this)))state=6;
        }catch(RuntimeException e){state=6;}
    }
    public void discover(){
        try{
            if(!registered)return;
            Intent i=new Intent(BluetoothAdapter.ACTION_REQUEST_DISCOVERABLE);
            i.putExtra(BluetoothAdapter.EXTRA_DISCOVERABLE_DURATION,120);
            startActivityForResult(i,703);
        }catch(RuntimeException e){state=6;}
    }
    public void reconnect(){
        try{
            if(registered && hid!=null && lastHost!=null && host==null){
                state=4;if(!hid.connect(lastHost))state=3;
            }
        }catch(RuntimeException e){state=6;}
    }
    public void stop(){
        try{
            if(hid!=null){hid.unregisterApp();if(adapter!=null)adapter.closeProfileProxy(BluetoothProfile.HID_DEVICE,hid);}
        }catch(RuntimeException ignored){}
        hid=null;host=null;registered=false;state=0;
    }
    @Override public void onDestroy(){stop();super.onDestroy();}
    @JavascriptInterface public boolean bluetoothKey(int code){
        try{return registered && HidCodes.send(hid,host,code,reportMode);}
        catch(RuntimeException e){return false;}
    }
    @JavascriptInterface public boolean infrared(int code){
        try{return IrCodes.send((ConsumerIrManager)getSystemService(CONSUMER_IR_SERVICE),code);}
        catch(RuntimeException e){return false;}
    }
    @JavascriptInterface public boolean customNec(int address,int command){
        if(address<0||address>65535||command<0||command>255)return false;
        try{
            ConsumerIrManager ir=(ConsumerIrManager)getSystemService(CONSUMER_IR_SERVICE);
            if(ir==null||!ir.hasIrEmitter())return false;
            int word=address|(command<<16)|((command^255)<<24);
            int[] p=new int[68];p[0]=9000;p[1]=4500;
            for(int j=2;j<66;j+=2){p[j]=560;p[j+1]=(word&1)!=0?1690:560;word>>>=1;}
            p[66]=560;p[67]=12000;ir.transmit(38000,p);return true;
        }catch(RuntimeException e){return false;}
    }
    @Override public boolean dispatchKeyEvent(KeyEvent event){
        int k=event.getKeyCode();
        if(k==24||k==25){
            if(event.getAction()==KeyEvent.ACTION_DOWN && panel!=null)
                panel.evaluateJavascript("window.hardwareVolume && window.hardwareVolume("+k+")",null);
            return true;
        }
        return super.dispatchKeyEvent(event);
    }
}
