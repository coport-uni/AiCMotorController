
using System;
using System.Collections.Generic;
using System.Linq;
using System.Runtime.InteropServices;
using System.Text;
using System.Threading.Tasks;

namespace ACSMotion.Sample.Service
{
    public abstract class ACSMotionSDK
    {
        public const string sdkDllPath = "../../acsdk/ACSMotion_x64.dll";

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern IntPtr acs_info();

        public static ACSDK_Info GetACSDKInfo()
        {
            IntPtr infoPtr = acs_info();
            ACSDK_Info info = Marshal.PtrToStructure<ACSDK_Info>(infoPtr);

            return info;
        }


        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_init(string aLibPath, string aArch, int aProductType);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern void acs_free();

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern IntPtr acs_addDevice();

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_deleteDevice(IntPtr aAxisHandle);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern void acs_ClearDevice();

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        public static extern int acs_configProtocol(
                                    IntPtr aAxisHandle,
                                    int aProtocolTimeoutMs,
                                    int aRetryCount);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        public static extern int acs_configTCP(
                                    IntPtr aAxisHandle,
                                    [MarshalAs(UnmanagedType.LPStr)] string aAddress,
                                    int aPort,
                                    int aTimeoutMs,
                                    [MarshalAs(UnmanagedType.U1)] bool aAsyncConnect,
                                    [MarshalAs(UnmanagedType.U1)] bool aAutoReconnection,
                                    int aReconnectionIntervalMs,
                                    int aReconnectionCount);

        [DllImport(sdkDllPath, CharSet = CharSet.Ansi, CallingConvention = CallingConvention.Cdecl)]
        static public extern void acs_searchDevice(DoOnMsgResult aCallback);

        [DllImport(sdkDllPath, CharSet = CharSet.Ansi, CallingConvention = CallingConvention.Cdecl)]
        public static extern int acs_getConnectStatus(
                                    IntPtr aAxisHandle,
                                    DoOnConnectStatus aCallback,
                                    long aContext);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_connect(IntPtr aAxisHandle);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_ConnectAll();

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_disconnect(IntPtr aAxisHandle);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_DisconnectAll();

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getVersion(
                                    IntPtr aAxisHandle,
                                    out IntPtr outDriver,
                                    out IntPtr outController,
                                    out IntPtr outModelName);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setReset(IntPtr aAxisHandle);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setAlarmReset(IntPtr aAxisHandle);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getAlarmType(
                                    IntPtr aAxisHandle,
                                    ref int aAlarmType);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setSaveAllParamters(IntPtr aAxisHandle);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setServoEnable(IntPtr aAxisHandle, [MarshalAs(UnmanagedType.U1)] bool aEnabled);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getServoEnable(IntPtr aAxisHandle, [MarshalAs(UnmanagedType.U1)] out bool aEnabled);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setProgramStep(IntPtr aAxisHandle, int aStep);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setStartProgramMode(IntPtr aAxisHandle);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setStartIndexMode(IntPtr aAxisHandle);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setProgramPause(IntPtr aAxisHandle);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setSlowDownStop(IntPtr aAxisHandle);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setEmergencyStop(IntPtr aAxisHandle);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setHomeSearchMethod(IntPtr aAxisHandle, int aMethod);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setStartHomeSearch(IntPtr aAxisHandle);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setPositionOverride(
                                    IntPtr aAxisHandle,
                                    int aPosition);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setSpeedOverride(
                                    IntPtr aAxisHandle,
                                    int aSpeed);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setClearLogicPosition(IntPtr aAxisHandle);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setClearRealPosition(IntPtr aAxisHandle);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setClearPosition(IntPtr aAxisHandle);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getLogicPosition(IntPtr aAxisHandle, ref int aPos);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getRealPosition(IntPtr aAxisHandle, ref int aPos);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getLogicSpeed(IntPtr aAxisHandle, ref int aSpeed);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getRealSpeed(IntPtr aAxisHandle, ref int aSpeed);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getRunningMode(
                                    IntPtr aAxisHandle,
                                    ref int aRunningMode);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getPinInput(
                                    IntPtr aAxisHandle,
                                    ref int aInputStatus);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getPinOutput(
                                    IntPtr aAxisHandle,
                                    ref int aOutputStatus);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getDigitalInput(
                                    IntPtr aAxisHandle,
                                    int aIndex,
                                    ref int aInputStatus);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getDriveAlarmStatus(
                                    IntPtr aAxisHandle,
                                    ref int aAlarmStatus,
                                    ref int aWarning);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setHomeSearchPos(
                                    IntPtr aAxisHandle,
                                    int aPosition,
                                    int aMethod);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setMoveAbsPos(
                                    IntPtr aAxisHandle,
                                    int aStartSpeed,
                                    int aMaxSpeed,
                                    int aAccelTime,
                                    int aDecelTime,
                                    int aPosition);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setMoveIncPos(
                                    IntPtr aAxisHandle,
                                    int aStartSpeed,
                                    int aMaxSpeed,
                                    int aAccelTime,
                                    int aDecelTime,
                                    int aPosition);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setMove(
                                    IntPtr aAxisHandle,
                                    int aCmdMode,
                                    int aStartSpeed,
                                    int aMaxSpeed,
                                    int aAccelTime,
                                    int aDecelTime);

        [DllImport(sdkDllPath, CharSet = CharSet.Ansi, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getInPosition(
                                    IntPtr aAxisHandle,
                                    [MarshalAs(UnmanagedType.U1)] out bool aInPosition);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_ReadParamter(
                                    IntPtr aAxisHandle,
                                    [MarshalAs(UnmanagedType.LPStr)] string aCategory,
                                    [MarshalAs(UnmanagedType.LPStr)] string aParameterName,
                                    out IntPtr outJsonRet);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_WriteParamter(
                                IntPtr aAxisHandle,
                                [MarshalAs(UnmanagedType.LPStr)] string aCategory,
                                [MarshalAs(UnmanagedType.LPStr)] string aParameterName,
                                long aValue,
                                out IntPtr outJsonRet);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getLogicRotationSpeed(IntPtr aAxisHandle, ref int aSpeed);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getRealRotationSpeed(IntPtr aAxisHandle, ref int aSpeed);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getProgramStep(IntPtr aAxisHandle, ref int aStep);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getRemoteOutput(IntPtr aAxisHandle, ref int aOutputStatus);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getTemperature(IntPtr aAxisHandle, ref int aTemperature);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getLoadFactor(IntPtr aAxisHandle, ref int aLoadFactor);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getOperationStateH(IntPtr aAxisHandle, ref int aOperationState);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getOperationStateL(IntPtr aAxisHandle, ref int aOperationState);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getIOAxisStatus(
                                IntPtr aAxisHandle,
                                out IntPtr aStatusBuf);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getMotionStatus(
                                IntPtr aAxisHandle,
                                out IntPtr aStatusBuf);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getAllStatus(
                                IntPtr aAxisHandle,
                                out IntPtr aStatusBuf);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setProgramCommand(IntPtr aAxisHandle, int aStep, ref TProgData progData);

    }

}