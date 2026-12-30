# Advika Wireless Remote 1.0

A separate Android app for local remote control using **infrared and Bluetooth** only. Package `in.amit.advikawireless`, min Android 12/API 31, target API 34. It requests no Internet or Wi-Fi permissions and does not replace Advika TV Remote v6.

## Infrared

On a phone exposing Android ConsumerIrManager (such as the Realme 15 Pro with an accessible blaster), choose Infrared → Set up. The app has two candidate code families: CVTE/Reconnect NEC, and Sony SIRC. They are not verified against the user's TV. Test Volume − while the TV is on, or deliberately test Power. Only save the profile after watching the TV respond. A successful local transmit means the phone sent a waveform, not that the TV accepted the code. The previously tried standard CVTE and Sony profiles did not work on the user's TV; its power key may have a different protocol or address.

Custom NEC accepts an actual measured two-byte on-wire address (e.g. 00 F7) and the measured one-byte commands for individual keys. Enter two hexadecimal digits per command. The second address byte can be the complement of the first for standard NEC, or a distinct byte for extended NEC. The native transmitter uses a 38 kHz carrier, LSB-first NEC address bytes, command and inverted command. It transmits one bounded frame; omitted commands cannot be sent. This is not an IR learning receiver; a separate IR receiver or compatible capture tool is required to obtain exact values. Other IR protocols are not supported by custom NEC.

CVTE profile reference: https://iamkunal9.in/blog/wisdom-share-smart-cloud-tv-remote-codes-jio-remote (a different TV board; candidate only).

## Bluetooth

Bluetooth uses Android's **Bluetooth Classic HID Device** profile (keyboard and consumer/media controls), not BLE HOGP or a proprietary voice remote protocol. Phone and TV both need compatible HID support. The HS6621CG chip seen in the original remote supports BLE 5.1; that alone does not identify which protocol the TV accepts.

1. Select Bluetooth, open Set up and tap Enable Bluetooth remote. Grant Nearby devices permissions and turn Bluetooth on if Android prompts.
2. Wait for Ready to pair. Tap Make phone discoverable and accept the Android system confirmation. On the TV, open its Bluetooth / Remote & Accessories pairing screen. Select the phone/keyboard, pair and accept any system confirmation.
3. Wait for Bluetooth host connected, then test Volume − or direction controls. Classic HID keyboard arrows, Enter and Escape are standard; consumer controls and Home/Input/Power behavior depend on the TV's mapping. Boot protocol supports keyboard input only.
4. Keep the app open. BluetoothHidDevice registration may be removed automatically by Android when the app leaves the foreground. If it disconnects, re-enable it and use Reconnect last host when available, or pair again from the TV. Stop Bluetooth remote unregisters HID and closes the profile.
5. No TV discovery or pairing confirmation is fabricated. If the phone does not expose the HID Device profile, the TV refuses the phone as a Bluetooth accessory, or the TV needs its original BLE-only remote, this Bluetooth method will not work. This app does not emulate the original remote's BLE voice protocol.

Permissions: TRANSMIT_IR, BLUETOOTH_CONNECT and BLUETOOTH_ADVERTISE. No Bluetooth scan is performed by the phone. The TV discovers the phone. No Wi-Fi transport, streaming service shortcuts, network connection or background service. Physical phone volume keys route to the selected transport while the activity is open; the on-screen slider and haptics remain available. Power is a toggle; power-on from standby only works if the receiver remains available and accepts the signal.

Android references:
- https://developer.android.com/reference/android/bluetooth/BluetoothHidDevice
- https://developer.android.com/develop/connectivity/bluetooth/bt-permissions
- https://developer.android.com/reference/android/hardware/ConsumerIrManager

## Build and verification

Android Studio project: JDK 17, compile SDK 35, Gradle 8.9, Android Gradle plugin 8.7.3. Open the project in Android Studio or run `bash build-local.sh --android-sdk` with SDK and Gradle installed. Java source, HTML and the icon are bundled by Gradle.

The supplied test APK was produced locally with a deterministic subset Dalvik assembler because an Android SDK and Java compiler were unavailable in the build environment. It contains the same three native classes and embedded HTML with generated fixed signal/report tables. Run `bash build-local.sh --local-test` with Python 3 (cryptography) and Node.js. The offline builder writes AdvikaWireless.apk. It creates a local signing key if one does not exist; the supplied build has a separate signer from the existing Wi-Fi app. Do not share the private key; source archive excludes it. If you rebuild with a new signer, uninstall the prior test app before installing or keep using the supplied build.

Verification checks APK v2 cryptographic signature, binary manifest, DEX checksums/class records/branch and call operands, HID report descriptor and exact IR waveforms. The emitted Dalvik subset is also executed against mocked Android services to test permissions, registration, pairing callbacks, reports, custom NEC and hardware volume routing. Node.js tests the UI and command behavior. No Realme phone, physical IR emitter, Android runtime/emulator or TV was connected in this environment. Actual app installation, Bluetooth HID availability and IR/BT compatibility need device testing.
