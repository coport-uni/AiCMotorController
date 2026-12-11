// Copyright  : Autonics
// * history
// 2024/01/09 : Init demo program
// 2024/01/18 : connect/disconnect retry
using System;
using ACSMotion_API_Loader;
using System.Text;
using System.Windows.Forms;
using System.Threading;
using System.Drawing;
using System.Timers;
using System.Runtime.InteropServices;
using System.IO;
using System.Data;
using System.Threading.Tasks;
using System.Collections.Generic;
using Newtonsoft.Json;
using System.Collections.ObjectModel;
using Newtonsoft.Json.Linq;
using System.Collections.Concurrent;
using System.Linq;
using System.Security.Cryptography;
using System.Text.RegularExpressions;

namespace ACSMotionTest
{
    public partial class FormMain : Form
    {
        [DllImport("kernel32.dll")]
        private static extern uint GetPrivateProfileString(string section, string key, string defaultValue, StringBuilder returnedString, uint size, string filePath);

        [DllImport("kernel32.dll")]
        private static extern bool WritePrivateProfileString(string section, string key, string value, string filePath);

        private IntPtr pAxisHandle = IntPtr.Zero;
        private bool mCommConnected = false;
        private int mPosLogic = 0;
        private int mRunningMode = 0;
        private bool mInPosition = false;
        private int mPosReal = 0;
        private uint mIncTick = 0;
        private string mIniFile;
        private bool isSearching = false;

        private DoOnMsgResult callbackResult;
        private GCHandle callbackHandle;
        private DoOnConnectStatus onConnectStatusCallback;

        private ACSMotionSDK2 acsMotion = null;

        private Queue<SDKAPIMode> commandQueue = new Queue<SDKAPIMode>();
        private CancellationTokenSource cancellationTokenSource = new CancellationTokenSource();
        private ObservableCollection<DeviceInfo> deviceInfoCollection = new ObservableCollection<DeviceInfo>();
        private readonly ConcurrentQueue<string> _searchJsonQueue = new ConcurrentQueue<string>();
        private System.Windows.Forms.Timer searchTimer = new System.Windows.Forms.Timer();
        private System.Windows.Forms.Timer searchTimeoutTimer = new System.Windows.Forms.Timer();

        enum SDKAPIMode
        {
            None,
            GetDriverInfo,
            ServoEnable,
            Monitoring,
            MoveCW,
            MoveCCW,
            StopSlow,
            Reset,
            AlarmReset,
            ClearPosition,
            EmgStop,
            AbsPos,
            IncPos,
            GoHome,
            WriteParameter,
            ReadParameter
        }

        //-------------------------------------------------------------------------------
        // description : Initialize FormMain
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        public FormMain()
        {
            InitializeComponent();

            _ = typeof(Newtonsoft.Json.JsonConvert).Assembly.FullName;

            readConfig();

            setLoadedUI(false);
            setConnectedUI(false);

            callbackResult = new DoOnMsgResult(OnMsgResult);
            callbackHandle = GCHandle.Alloc(callbackResult, GCHandleType.Normal);
            onConnectStatusCallback = new DoOnConnectStatus(OnConnectStatus);

            InitializeSettings();

            this.FormClosing += FormMain_FormClosing;
        }

        private void InitializeSettings()
        {
            deviceInfoCollection.CollectionChanged += DeviceCollection_CollectionChanged;
            listViewDeviceModels.SelectedIndexChanged += listViewDeviceModels_SelectedIndexChanged;

            listViewDeviceModels.FullRowSelect = true;
            listViewDeviceModels.View = View.Details;
            listViewDeviceModels.Columns.Add("IP Address", 85);
            listViewDeviceModels.Columns.Add("Port", 40);

            searchTimer.Interval = 2000;
            searchTimer.Tick += SearchTimer_Tick;

            searchTimeoutTimer.Interval = 10000; // timeout after 10 seconds
            searchTimeoutTimer.Tick += SearchTimeoutTimer_Tick;
        }

        //-------------------------------------------------------------------------------
        // description : Form closing handler
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void FormMain_FormClosing(object sender, FormClosingEventArgs e)
        {
            cancellationTokenSource.Cancel();

            // stop search if running
            StopSearch();

            // release GC handle
            if (callbackHandle.IsAllocated)
            {
                callbackHandle.Free();
            }
        }

        //-------------------------------------------------------------------------------
        // description : Search timeout tick handler
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void SearchTimeoutTimer_Tick(object sender, EventArgs e)
        {
            searchTimeoutTimer.Stop();

            if (isSearching)
            {
                addEvent("Search timeout - forced complete");
                isSearching = false;
                btnSDKLoad.Enabled = true;
                lblStatus.Text = "Search timed out.";
                progressBar.Style = ProgressBarStyle.Continuous;
                progressBar.Value = 100;
            }
        }

        //-------------------------------------------------------------------------------
        // description : Stop ongoing search
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void StopSearch()
        {
            if (isSearching)
            {
                isSearching = false;
                searchTimer.Stop();
                lblStatus.Text = "Search stopped.";
                progressBar.Style = ProgressBarStyle.Continuous;
                progressBar.Value = 0;
                btnSDKLoad.Enabled = true;
                addEvent("Search has been stopped.");
            }
        }

        //-------------------------------------------------------------------------------
        // description : Read config.ini
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void readConfig()
        {
            mIniFile = Path.Combine(Environment.CurrentDirectory, "config.ini");
            if (File.Exists(mIniFile) == false)
            {
                File.Create(mIniFile);
            }

            StringBuilder sb = new StringBuilder { Capacity = 100 }; // property initializer style
            GetPrivateProfileString("config", "ip address", "192.168.0.11", sb, (uint)sb.Capacity, mIniFile);
            tbxIPAddr.Text = sb.ToString();

            StringBuilder sbInterval = new StringBuilder { Capacity = 100 }; // property initializer style
            GetPrivateProfileString("config", "interval", "100", sbInterval, (uint)sbInterval.Capacity, mIniFile);
            tbxInterval.Text = sbInterval.ToString();
        }

        //-------------------------------------------------------------------------------
        // description : Write config.ini
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void writeConfig()
        {
            mIniFile = Path.Combine(Environment.CurrentDirectory, "config.ini");
            if (File.Exists(mIniFile) == false)
            {
                File.Create(mIniFile);
            }

            WritePrivateProfileString("config", "ip address", tbxIPAddr.Text, mIniFile);
            WritePrivateProfileString("config", "interval", tbxInterval.Text, mIniFile);
        }

        //-------------------------------------------------------------------------------
        // description : Append an event log line
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void addEvent(String aData)
        {
            if (InvokeRequired)
            {
                Invoke(new Action<string>(addEvent), aData);
                return;
            }
            lbxMessage.Items.Add(DateTime.Now.ToString("HH:mm:ss.fff") + " : " + aData);
            lbxMessage.SelectedIndex = lbxMessage.Items.Count - 1;
        }

        //-------------------------------------------------------------------------------
        // description : Set UI state for "SDK loaded"
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void setLoadedUI(bool aLoaded)
        {
            if (aLoaded)
            {
                btnConnect.Enabled = true;
                btnSearch.Enabled = true;
                btnDisconnect.Enabled = false;
            }
            else
            {
                btnConnect.Enabled = false;
                btnSearch.Enabled = false;
                btnDisconnect.Enabled = false;
            }

            btnReset.Enabled = false;
            btnAlarmReset.Enabled = false;
        }

        //-------------------------------------------------------------------------------
        // description : Set UI state for "connected"
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void setConnectedUI(bool aConnected)
        {
            tbxIPAddr.Enabled = !aConnected;
            tbxPort.Enabled = !aConnected;

            btnGetDeviceInfo.Enabled = aConnected;
            cbxServoEnabled.Enabled = aConnected;
            btnCW.Enabled = aConnected;
            btnCCW.Enabled = aConnected;
            btnAbsPos.Enabled = aConnected;
            btnIncPos.Enabled = aConnected;
            btnHome.Enabled = aConnected;
            btnIO.Enabled = aConnected;
            btnProgramStep.Enabled = aConnected;
            btnReadParameter.Enabled = aConnected;
            btnWriteParameter.Enabled = aConnected;

            tbxCWStartSpeed.Enabled = aConnected;
            tbxCWMaxSpeed.Enabled = aConnected;
            tbxCWAccelTime.Enabled = aConnected;
            tbxCWDecelTime.Enabled = aConnected;

            tbxCCWStartSpeed.Enabled = aConnected;
            tbxCCWMaxSpeed.Enabled = aConnected;
            tbxCCWAccelTime.Enabled = aConnected;
            tbxCCWDecelTime.Enabled = aConnected;

            tbxAbsStartSpeed.Enabled = aConnected;
            tbxAbsMaxSpeed.Enabled = aConnected;
            tbxAbsAccelTime.Enabled = aConnected;
            tbxAbsDecelTime.Enabled = aConnected;
            tbxAbsPos.Enabled = aConnected;
            tbxIncStartSpeed.Enabled = aConnected;
            tbxIncMaxSpeed.Enabled = aConnected;
            tbxIncAccelTime.Enabled = aConnected;
            tbxIncDecelTime.Enabled = aConnected;
            tbxIncPos.Enabled = aConnected;

            btnStopSlow.Enabled = aConnected;
            btnEmgStop.Enabled = aConnected;

            btnCWJog.Enabled = aConnected;
            btnCCWJog.Enabled = aConnected;
            cbxHomeSearch.Enabled = aConnected;

            btnStatus.Enabled = aConnected;
            btnClearPos.Enabled = aConnected;
            btnProgramStep.Enabled = aConnected;

            if (aConnected) cbxHomeSearch.SelectedIndex = 0;
        }

        //-------------------------------------------------------------------------------
        // description : Initialize/Free SDK
        // argument    : aLoad == true to load, false to unload
        // return      : success flag
        //-------------------------------------------------------------------------------
        private bool loadSDK(bool aLoad)
        {
            if (aLoad)
            {
                acsMotion = new ACSMotionSDK2("../../../acsdk");

                ACSDK_Info info = acsMotion.GetInfo();

                addEvent("Name        : " + info.name);
                addEvent("Description : " + info.description);
                addEvent("Company     : " + info.company);
                addEvent("Build       : " + info.builddate);

                lbSDKVer.Text = string.Format("{0}.{1}.{2}.{3} {4}", info.major, info.minor, info.patch, info.build, info.builddate);

                mCommConnected = false;
                int ret = acsMotion.acs_init("../../../acsdk", "x64", 0);

                if (ret == acs_return.AC_OK)
                {
                    pAxisHandle = acsMotion.acs_addDevice();
                    if (pAxisHandle != IntPtr.Zero)
                    {
                        addEvent("loaded SDK");
                        btnSDKLoad.Text = "SDK Unload";
                        setLoadedUI(true);

                        return true;
                    }
                }
            }
            else
            {
                // --- stop search/timers ---
                StopSearch(); // isSearching=false, reset progress/timers
                if (searchTimeoutTimer != null) searchTimeoutTimer.Stop();
                if (searchTimer != null) searchTimer.Stop();

                // --- drain callback queue (ConcurrentQueue has no Clear) ---
                string tmp;
                while (_searchJsonQueue.TryDequeue(out tmp)) { }

                // --- clear device collection/list view ---
                if (deviceInfoCollection.Count > 0) deviceInfoCollection.Clear();
                if (listViewDeviceModels.Items.Count > 0) listViewDeviceModels.Items.Clear();

                // --- reset UI progress/status ---
                lblStatus.Text = "SDK unloaded.";
                progressBar.Style = ProgressBarStyle.Continuous;
                progressBar.Value = 0;

                // --- comm/timer status ---
                tbxInterval.Enabled = true;
                timerPos.Enabled = false;
                mCommConnected = false;

                // --- release handle/SDK resources ---
                pAxisHandle = IntPtr.Zero;
                if (acsMotion != null)
                {
                    try { acsMotion.acs_free(); }
                    catch { /* ignore */ }
                    acsMotion = null; // release reference
                }

                // --- buttons/labels/UI state ---
                addEvent("unloaded SDK");
                btnSDKLoad.Text = "SDK Load";
                lbSDKVer.Text = "---";
                setLoadedUI(false);

                return true;
            }

            return false;
        }

        //-------------------------------------------------------------------------------
        // description : Monitoring timer tick
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void timerPos_Tick(object sender, EventArgs e)
        {
            lbTimer.Text = $"{mIncTick++}";
            if (mIncTick > UInt32.MaxValue) mIncTick = 0;

            commandQueue.Enqueue(SDKAPIMode.Monitoring);

            ProcessCommandQueue();
        }

        //-------------------------------------------------------------------------------
        // description : Process commands in the queue
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void ProcessCommandQueue()
        {
            while (commandQueue.Count > 0)
            {
                var nextCommand = commandQueue.Dequeue();
                sdkAPI(nextCommand);
            }
        }

        //-------------------------------------------------------------------------------
        // description : Load/Unload SDK button handler
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void btnSDKLoad_Click(object sender, EventArgs e)
        {
            if (pAxisHandle == IntPtr.Zero)
                loadSDK(true);
            else
                loadSDK(false);
        }

        //-------------------------------------------------------------------------------
        // description : Connect button handler
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void btnConnect_Click(object sender, EventArgs e)
        {
            if (pAxisHandle != IntPtr.Zero)
            {
                mIncTick = 0;

                btnConnect.Enabled = false;
                btnDisconnect.Enabled = false;

                writeConfig();

                addEvent($"connecting : {tbxIPAddr.Text}");

                // Configure protocol settings for this axis/device:
                //   _deviceHandle : handle of the axis/device (IntPtr)
                //   1000           : protocol timeout in milliseconds (1 s)
                //   3              : number of retry attempts on failure
                acsMotion.acs_configProtocol(pAxisHandle, 1000, 3);

                // Timeout: 2000ms, asynchronous connect: false, auto reconnection: true, reconnection interval: 1000ms, reconnection count: 3
                acsMotion.acs_configTCP(pAxisHandle, tbxIPAddr.Text, Int32.Parse(tbxPort.Text), 2000, false, true, 1000, 3);

                // 1) Create a string used as a callback context identifier
                string myCtxString = "Context TEST";

                // 2) Pin the string so GC won't move/collect it
                GCHandle connectCtxHandle = GCHandle.Alloc(myCtxString, GCHandleType.Normal);

                // 3) Convert pinned handle to IntPtr -> long (matches API’s aContext type)
                long ctx = GCHandle.ToIntPtr(connectCtxHandle).ToInt64();

                // 4) Register connect-status callback with context
                acsMotion.acs_getConnectStatus(pAxisHandle, onConnectStatusCallback, ctx);

                // Single-device connection:
                // Open a TCP session for this axis.
                // Returns AC_OK on success, negative error code on failure
                int ret = acsMotion.acs_connect(pAxisHandle);
                if (ret != acs_return.AC_OK)
                {
                    btnConnect.Enabled = true;
                    addEvent($"connect error      : {ret}");
                    //ACSMotionSDK.acs_free();
                }
                else
                {
                    addEvent("connected ok : " + tbxIPAddr.Text);

                    mCommConnected = true;

                    btnDisconnect.Enabled = true;

                    // get Servo Enable
                    addEvent("get Servo Status...");
                    bool bServoEnabled;
                    if (acsMotion.acs_getServoEnable(pAxisHandle, out bServoEnabled) == acs_return.AC_OK)
                    {
                        cbxServoEnabled.Checked = bServoEnabled;
                        addEvent($"get Servo Status : {bServoEnabled}");
                    }

                    timerPos.Interval = Int32.Parse(tbxInterval.Text);
                    timerPos.Enabled = true;
                    tbxInterval.Enabled = false;
                }

                // ConnectAll example:
                // Attempts to connect all added axis handles in one call.
                // Returns AC_OK if all connected successfully, otherwise a negative error code.
                /*
                int rc = ACSMotionSDK.acs_ConnectAll();
                if (rc != acs_return.AC_OK)
                {
                    Console.WriteLine($"ConnectAll error: {rc}");
                }
                */

                btnReset.Enabled = mCommConnected;
                btnAlarmReset.Enabled = mCommConnected;

                setConnectedUI(mCommConnected);
            }
        }

        //-------------------------------------------------------------------------------
        // description : Connection status callback
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private int OnConnectStatus(long ctx, string msg, int status, string buff)
        {
            var handle = GCHandle.FromIntPtr(new IntPtr(ctx));
            string ctxStr = handle.Target as string;
            handle.Free();

            BeginInvoke((Action)(() =>
            {
                addEvent($"[CTX={ctxStr}] msg={msg}, code={status}, buff={buff}");
            }));

            return acs_return.AC_OK;
        }

        //-------------------------------------------------------------------------------
        // description : Disconnect button handler
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void btnDisconnect_Click(object sender, EventArgs e)
        {
            timerPos.Enabled = false;

            int ret = acsMotion.acs_disconnect(pAxisHandle);
            if (ret < 0)
            {
                addEvent($"disConnect error      : {ret}");
            }
            else
            {
                addEvent($"disconnected ok : {tbxIPAddr.Text}");
                mCommConnected = false;

                btnConnect.Enabled = true;
                btnDisconnect.Enabled = false;

                btnReset.Enabled = mCommConnected;
                btnAlarmReset.Enabled = mCommConnected;

                setConnectedUI(mCommConnected);
            }
        }

        //-------------------------------------------------------------------------------
        // description : Get device information button handler
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void btnGetDeviceInfo_Click(object sender, EventArgs e)
        {
            commandQueue.Enqueue(SDKAPIMode.GetDriverInfo);
        }

        //-------------------------------------------------------------------------------
        // description : Servo on/off checkbox handler
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void cbxServoEnabled_CheckedChanged(object sender, EventArgs e)
        {
            commandQueue.Enqueue(SDKAPIMode.ServoEnable);
        }

        //-------------------------------------------------------------------------------
        // description : Home search button handler
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void btnHome_Click(object sender, EventArgs e)
        {
            commandQueue.Enqueue(SDKAPIMode.GoHome);
        }

        //-------------------------------------------------------------------------------
        // description : I/O Status button
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void btnIO_Click(object sender, EventArgs e)
        {
            int ret;
            int pinInput = 0;
            int digitalInput1 = 0;
            int digitalInput2 = 0;
            int digitalInput3 = 0;
            ret = ACSMotionSDK.acs_getPinInput(pAxisHandle, ref pinInput);
            ret = ACSMotionSDK.acs_getDigitalInput(pAxisHandle, 1, ref digitalInput1);
            ret = ACSMotionSDK.acs_getDigitalInput(pAxisHandle, 2, ref digitalInput2);
            ret = ACSMotionSDK.acs_getDigitalInput(pAxisHandle, 3, ref digitalInput3);

            addEvent(string.Format("IO Status : pinInput-{0}, digitalInput1-{1}, digitalInput2-{2}, digitalInput3-{3}", pinInput, digitalInput1, digitalInput2, digitalInput3));
        }

        //-------------------------------------------------------------------------------
        // description : Program step button handler
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void btnProgramStep_Click(object sender, EventArgs e)
        {
            int ret;
            ret = acsMotion.acs_setProgramStep(pAxisHandle, 0);

            ret = acsMotion.acs_setStartProgramMode(pAxisHandle);
        }

        //-------------------------------------------------------------------------------
        // description : Read parameter button handler
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void btnReadParameter_Click(object sender, EventArgs e)
        {
            commandQueue.Enqueue(SDKAPIMode.ReadParameter);
        }

        //-------------------------------------------------------------------------------
        // description : Write parameter button handler
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void btnWriteParameter_Click(object sender, EventArgs e)
        {
            commandQueue.Enqueue(SDKAPIMode.WriteParameter);
        }

        //-------------------------------------------------------------------------------
        // description : CW move button handler
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void btnCW_Click(object sender, EventArgs e)
        {
            if (mInPosition)
            {
                commandQueue.Enqueue(SDKAPIMode.MoveCW);

                setConnectedUI(false);
                btnStopSlow.Enabled = true;
                btnEmgStop.Enabled = true;
            }
            else
            {
                addEvent($"servo enabled : {cbxServoEnabled.Checked}");
            }
        }

        //-------------------------------------------------------------------------------
        // description : CCW move button handler
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void btnCCW_Click(object sender, EventArgs e)
        {
            if (mInPosition)
            {
                commandQueue.Enqueue(SDKAPIMode.MoveCCW);

                setConnectedUI(false);
                btnStopSlow.Enabled = true;
                btnEmgStop.Enabled = true;
            }
            else
            {
                addEvent($"servo enabled : {cbxServoEnabled.Checked}");
            }
        }

        //-------------------------------------------------------------------------------
        // description : Absolute position move button handler
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void btnAbsPos_Click(object sender, EventArgs e)
        {
            setConnectedUI(false);
            btnStopSlow.Enabled = true;
            btnEmgStop.Enabled = true;
            if (!timerInPosition.Enabled) timerInPosition.Enabled = true;

            commandQueue.Enqueue(SDKAPIMode.AbsPos);
        }

        //-------------------------------------------------------------------------------
        // description : Incremental position move button handler
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void bnIncPos_Click(object sender, EventArgs e)
        {
            setConnectedUI(false);
            btnStopSlow.Enabled = true;
            btnEmgStop.Enabled = true;
            if (!timerInPosition.Enabled) timerInPosition.Enabled = true;

            commandQueue.Enqueue(SDKAPIMode.IncPos);
        }

        //-------------------------------------------------------------------------------
        // description : Slow stop button handler
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void btnStopSlow_Click(object sender, EventArgs e)
        {
            commandQueue.Enqueue(SDKAPIMode.StopSlow);
            timerInPosition.Enabled = true;
        }

        //-------------------------------------------------------------------------------
        // description : Emergency stop button handler
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void btnEmgStop_Click(object sender, EventArgs e)
        {
            sdkAPI(SDKAPIMode.EmgStop);
        }

        //-------------------------------------------------------------------------------
        // description : CW jog (mouse down)
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void btnCWJog_MouseDown(object sender, MouseEventArgs e)
        {
            commandQueue.Enqueue(SDKAPIMode.MoveCW);
        }

        //-------------------------------------------------------------------------------
        // description : Stop CW jog (mouse up)
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void btnCWJog_MouseUp(object sender, MouseEventArgs e)
        {
            commandQueue.Enqueue(SDKAPIMode.StopSlow);
        }

        //-------------------------------------------------------------------------------
        // description : CCW jog (mouse down)
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void btnCCWJog_MouseDown(object sender, MouseEventArgs e)
        {
            commandQueue.Enqueue(SDKAPIMode.MoveCCW);
        }

        //-------------------------------------------------------------------------------
        // description : Stop CCW jog (mouse up)
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void btnCCWJog_MouseUp(object sender, MouseEventArgs e)
        {
            commandQueue.Enqueue(SDKAPIMode.StopSlow);
        }

        //-------------------------------------------------------------------------------
        // description : Copy log to clipboard
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void copyToolStripMenuItem_Click(object sender, EventArgs e)
        {
            var sb = new StringBuilder();
            foreach (string s in lbxMessage.Items)
                sb.AppendLine(s);

            Clipboard.SetText(sb.ToString());
        }

        //-------------------------------------------------------------------------------
        // description : Clear log list
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void clearToolStripMenuItem_Click(object sender, EventArgs e)
        {
            lbxMessage.Items.Clear();
        }

        //-------------------------------------------------------------------------------
        // description : Reset button handler
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void btnReset_Click(object sender, EventArgs e)
        {
            commandQueue.Enqueue(SDKAPIMode.Reset);
        }

        //-------------------------------------------------------------------------------
        // description : Alarm reset button handler
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void btnAlarmReset_Click(object sender, EventArgs e)
        {
            commandQueue.Enqueue(SDKAPIMode.AlarmReset);
            setConnectedUI(true);
        }

        //-------------------------------------------------------------------------------
        // description : Clear position button handler
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void btnClearPos_Click(object sender, EventArgs e)
        {
            commandQueue.Enqueue(SDKAPIMode.ClearPosition);
        }

        //-------------------------------------------------------------------------------
        // description : Command dispatcher
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void sdkAPI(SDKAPIMode aMode)
        {
            if (!mCommConnected) return;

            try
            {
                if (cancellationTokenSource.Token.IsCancellationRequested) return;

                switch (aMode)
                {
                    case SDKAPIMode.GetDriverInfo:
                        ProcessGetDriverInfo();
                        break;

                    case SDKAPIMode.ServoEnable:
                        ProcessServoEnable();
                        break;

                    case SDKAPIMode.MoveCW:
                        if (SetCW() != acs_return.AC_OK) setConnectedUI(true);
                        break;

                    case SDKAPIMode.MoveCCW:
                        if (SetCCW() != acs_return.AC_OK) setConnectedUI(true);
                        break;

                    case SDKAPIMode.StopSlow:
                        SetStopSlow();
                        break;

                    case SDKAPIMode.Reset:
                        ProcessReset();
                        break;

                    case SDKAPIMode.AlarmReset:
                        ProcessAlarmReset();
                        break;

                    case SDKAPIMode.ClearPosition:
                        ProcessClearPosition();
                        break;

                    case SDKAPIMode.EmgStop:
                        ProcessEmergencyStop();
                        break;

                    case SDKAPIMode.GoHome:
                        ProcessGoHome();
                        break;

                    case SDKAPIMode.ReadParameter:
                        ProcessReadParameter();
                        break;

                    case SDKAPIMode.WriteParameter:
                        ProcessWriteParameter();
                        break;

                    case SDKAPIMode.AbsPos:
                        ProcessAbsolutePosition();
                        break;

                    case SDKAPIMode.IncPos:
                        ProcessIncrementalPosition();
                        break;

                    case SDKAPIMode.Monitoring:
                        ProcessMonitoring();
                        break;
                }
            }
            catch (Exception ex)
            {
                addEvent(ex.Message);
            }
        }

        //-------------------------------------------------------------------------------
        // description : CW move command
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private int SetCW()
        {
            int ret = 0;
            const int command_CW = 6;

            // User input validation
            if (!int.TryParse(tbxCWStartSpeed.Text, out int iStartSpeed) ||
                !int.TryParse(tbxCWMaxSpeed.Text, out int iMaxSpeed) ||
                !int.TryParse(tbxCWAccelTime.Text, out int iAccelTime) ||
                !int.TryParse(tbxCWDecelTime.Text, out int iDecelTime))
            {
                addEvent("Invalues.");
                return -1; // validation failed
            }

            addEvent($"CW : [{iStartSpeed}, {iMaxSpeed}, {iAccelTime}, {iDecelTime}] Logic Pos: {mPosLogic}, Real Pos: {mPosReal}");

            try
            {
                ret = acsMotion.acs_setMove(pAxisHandle, command_CW, iStartSpeed, iMaxSpeed, iAccelTime, iDecelTime);

                if (ret != acs_return.AC_OK)
                {
                    addEvent($"CW fail : {ret}");
                }
            }
            catch (Exception ex)
            {
                addEvent($"Error while setting CW: {ex.Message}");
                return -1;
            }

            return ret;
        }

        //-------------------------------------------------------------------------------
        // description : CCW move command
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private int SetCCW()
        {
            int ret = 0;
            const int command_CCW = 7;

            // User input validation
            if (!int.TryParse(tbxCCWStartSpeed.Text, out int iStartSpeed) ||
                !int.TryParse(tbxCCWMaxSpeed.Text, out int iMaxSpeed) ||
                !int.TryParse(tbxCCWAccelTime.Text, out int iAccelTime) ||
                !int.TryParse(tbxCCWDecelTime.Text, out int iDecelTime))
            {
                addEvent("Invalid input values.");
                return -1; // validation failed
            }

            addEvent($"CCW : [{iStartSpeed}, {iMaxSpeed}, {iAccelTime}, {iDecelTime}] Logic Pos: {mPosLogic}, Real Pos: {mPosReal}");

            try
            {
                ret = acsMotion.acs_setMove(pAxisHandle, command_CCW, iStartSpeed, iMaxSpeed, iAccelTime, iDecelTime);

                if (ret != acs_return.AC_OK)
                {
                    addEvent($"CCW fail : {ret}");
                }
            }
            catch (Exception ex)
            {
                addEvent($"Error while setting CCW: {ex.Message}");
                return -1;
            }

            return ret;
        }

        //-------------------------------------------------------------------------------
        // description : Slow stop command
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void SetStopSlow()
        {
            int ret = 0;
            ret = acsMotion.acs_setSlowDownStop(pAxisHandle);
            UpdateUI(() => addEvent($"Stop Slow : {ret}"));
        }

        //-------------------------------------------------------------------------------
        // description : Get driver information command
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void ProcessGetDriverInfo()
        {
            IntPtr ptrDriver, ptrController, ptrModel;

            int result = acsMotion.acs_getVersion(
                pAxisHandle,
                out ptrDriver,
                out ptrController,
                out ptrModel
            );

            if (result == acs_return.AC_OK)
            {
                string driver = Marshal.PtrToStringAnsi(ptrDriver) ?? string.Empty;
                string controller = Marshal.PtrToStringAnsi(ptrController) ?? string.Empty;
                string modelName = Marshal.PtrToStringAnsi(ptrModel) ?? string.Empty;

                UpdateUI(() =>
                {
                    addEvent($"Driver Version      : {driver}");
                    addEvent($"Controller Version  : {controller}");
                    addEvent($"Model Name          : {modelName}");
                });
            }
            else
            {
                UpdateUI(() =>
                {
                    addEvent($"acs_getVersion failed: {result}");
                });
            }
        }

        //-------------------------------------------------------------------------------
        // description : Servo on/off command
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void ProcessServoEnable()
        {
            bool servoEnabled = InvokeReadValue(() => cbxServoEnabled.Checked);
            UpdateUI(() => addEvent($"Servo Enabled : {servoEnabled}"));
            acsMotion.acs_setServoEnable(pAxisHandle, servoEnabled);
        }

        //-------------------------------------------------------------------------------
        // description : Reset command
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void ProcessReset()
        {
            if (acsMotion.acs_setReset(pAxisHandle) == acs_return.AC_OK)
            {
                Thread.Sleep(1000);
                UpdateUI(() => btnSDKLoad.PerformClick());
            }
        }

        //-------------------------------------------------------------------------------
        // description : Alarm reset command
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void ProcessAlarmReset()
        {
            acsMotion.acs_setAlarmReset(pAxisHandle);
            UpdateUI(() => addEvent("Alarm Reset"));
        }

        //-------------------------------------------------------------------------------
        // description : Clear position command
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void ProcessClearPosition()
        {
            acsMotion.acs_setClearPosition(pAxisHandle);
            UpdateUI(() => addEvent("Clear Position"));
        }

        //-------------------------------------------------------------------------------
        // description : Emergency stop command
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void ProcessEmergencyStop()
        {
            acsMotion.acs_setEmergencyStop(pAxisHandle);
            UpdateUI(() => addEvent("Emergency Stop"));
        }

        //-------------------------------------------------------------------------------
        // description : Home search command
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void ProcessGoHome()
        {
            int homeSearchIndex = InvokeReadValue(() => cbxHomeSearch.SelectedIndex);
            acsMotion.acs_setHomeSearchMethod(pAxisHandle, homeSearchIndex);
            acsMotion.acs_setStartHomeSearch(pAxisHandle);
        }

        //-------------------------------------------------------------------------------
        // description : Read parameter command
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void ProcessReadParameter()
        {
            IntPtr ptrJson;
            int ret = acsMotion.acs_ReadParamter(
                pAxisHandle,
                "Operation Control Group",
                "Max Speed",
                out ptrJson
            );

            if (ret == acs_return.AC_OK)
            {
                string jsonString = Marshal.PtrToStringAnsi(ptrJson) ?? string.Empty;

                try
                {
                    CommResponse response = JsonConvert.DeserializeObject<CommResponse>(jsonString);
                    if (response != null && response.response.Count > 0)
                    {
                        var item = response.response[0];
                        UpdateUI(() =>
                            addEvent($"Parameter Name : {item.parameter}, Parameter Value : {item.value}")
                        );

                        if (!string.IsNullOrEmpty(item.valueList))
                        {
                            UpdateUI(() =>
                                addEvent($"   Value List : {item.valueList}, Value : {item.value}")
                            );
                        }

                        if (item.bitList != null)
                        {
                            foreach (var bit in item.bitList)
                            {
                                UpdateUI(() =>
                                    addEvent($"   {bit.Key} : {bit.Value}")
                                );
                            }
                        }
                    }
                }
                catch (JsonException ex)
                {
                    UpdateUI(() =>
                        addEvent($"JSON parsing error: {ex.Message}. Original JSON: {jsonString}")
                    );
                }
            }
            else
            {
                UpdateUI(() =>
                    addEvent($"acs_ReadParamter failed: {ret}")
                );
            }
        }

        //-------------------------------------------------------------------------------
        // description : Write parameter command
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void ProcessWriteParameter()
        {
            IntPtr ptrJson;

            int ret = acsMotion.acs_WriteParamter(
                pAxisHandle,
                "Operation Control Group",
                "Max Speed",
                100L,
                out ptrJson
            );

            if (ret == acs_return.AC_OK && ptrJson != IntPtr.Zero)
            {
                string json = Marshal.PtrToStringAnsi(ptrJson) ?? "";
                UpdateUI(() => addEvent(json));
            }
            else
            {
                UpdateUI(() => addEvent($"WriteParameter failed: {ret}"));
            }
        }

        //-------------------------------------------------------------------------------
        // description : Absolute position move command
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void ProcessAbsolutePosition()
        {
            var p = ReadMovementParameters(tbxAbsStartSpeed, tbxAbsMaxSpeed, tbxAbsAccelTime, tbxAbsDecelTime, tbxAbsPos);
            UpdateUI(() => addEvent($"AbsPos : {p.startSpeed}, {p.maxSpeed}, {p.accelTime}, {p.decelTime}, {p.pos}"));

            int rc = acsMotion.acs_setMoveAbsPos(pAxisHandle, p.startSpeed, p.maxSpeed, p.accelTime, p.decelTime, p.pos);

            UpdateUI(() =>
            {
                if (rc != acs_return.AC_OK)
                {
                    addEvent($"AbsPos fail : {rc}");
                    setConnectedUI(true);
                    timerInPosition.Enabled = false;
                }
                else
                {
                    setConnectedUI(false);
                    btnStopSlow.Enabled = true;
                    btnEmgStop.Enabled = true;
                    if (!timerInPosition.Enabled) timerInPosition.Enabled = true;
                }
            });
            timerPos.Enabled = true;
        }

        //-------------------------------------------------------------------------------
        // description : Incremental position move command
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void ProcessIncrementalPosition()
        {
            var p = ReadMovementParameters(tbxIncStartSpeed, tbxIncMaxSpeed, tbxIncAccelTime, tbxIncDecelTime, tbxIncPos);
            UpdateUI(() => addEvent($"IncPos : {p.startSpeed}, {p.maxSpeed}, {p.accelTime}, {p.decelTime}, {p.pos}"));

            int rc = acsMotion.acs_setMoveIncPos(pAxisHandle, p.startSpeed, p.maxSpeed, p.accelTime, p.decelTime, p.pos);

            UpdateUI(() =>
            {
                if (rc != acs_return.AC_OK)
                {
                    addEvent($"IncPos fail : {rc}");
                    setConnectedUI(true);
                    timerInPosition.Enabled = false;
                }
                else
                {
                    setConnectedUI(false);
                    btnStopSlow.Enabled = true;
                    btnEmgStop.Enabled = true;
                    if (!timerInPosition.Enabled) timerInPosition.Enabled = true;
                }
            });

            timerPos.Enabled = true;
        }

        //-------------------------------------------------------------------------------
        // description : Monitoring entry point
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void ProcessMonitoring()
        {
            if (pAxisHandle == IntPtr.Zero)
            {
                addEvent("Invalid SDK handle.");
                return;
            }

            GetAllStatus();
            //GetIOAxisStatus();
            //GetMotionStatus();
            //GetPositions();
            //GetPinAndDigitalInputs();
            //GetAlarmAndWarningStatuses();
            //GetInPositionStatus();
            //GetServoEnableStatus();
        }

        //-------------------------------------------------------------------------------
        // description : Utility to update UI thread-safely
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void UpdateUI(Action action)
        {
            if (this.IsHandleCreated && !this.IsDisposed)
            {
                Invoke(action);
            }
        }

        //-------------------------------------------------------------------------------
        // description : Utility to read values from UI thread
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private T InvokeReadValue<T>(Func<T> func)
        {
            if (this.IsHandleCreated && !this.IsDisposed)
            {
                return (T)Invoke(func);
            }
            return default;
        }

        //-------------------------------------------------------------------------------
        // description : Read movement parameters from UI
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private (int startSpeed, int maxSpeed, int accelTime, int decelTime, int pos) ReadMovementParameters(
            TextBox startSpeedBox, TextBox maxSpeedBox, TextBox accelTimeBox, TextBox decelTimeBox, TextBox posBox)
        {
            return (
                InvokeReadValue(() => Int32.Parse(startSpeedBox.Text)),
                InvokeReadValue(() => Int32.Parse(maxSpeedBox.Text)),
                InvokeReadValue(() => Int32.Parse(accelTimeBox.Text)),
                InvokeReadValue(() => Int32.Parse(decelTimeBox.Text)),
                InvokeReadValue(() => Int32.Parse(posBox.Text))
            );
        }

        //-------------------------------------------------------------------------------
        // description : Read parameters for "GetAllStatus" monitoring group
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void GetAllStatus()
        {
            if (pAxisHandle == IntPtr.Zero)
                throw new InvalidOperationException("Invalid SDK handle.");

            // 1) Call native function to get a pointer to the 20-long status buffer
            IntPtr statusPtr;
            int result = acsMotion.acs_getAllStatus(pAxisHandle, out statusPtr);
            if (result != acs_return.AC_OK)
            {
                addEvent($"GetAllStatus failed: {result}");
                return;
            }

            // 2) Read and parse values directly from unmanaged memory
            mRunningMode = (int)Marshal.ReadInt64(statusPtr, 0 * sizeof(long));    // [0] Running Mode
            mPosLogic = (int)Marshal.ReadInt64(statusPtr, 1 * sizeof(long));      // [1] Logic Position
            mPosReal = (int)Marshal.ReadInt64(statusPtr, 2 * sizeof(long));       // [2] Real Position
            long opStateH = Marshal.ReadInt64(statusPtr, 18 * sizeof(long));      // [18] Operation State H
            mInPosition = (opStateH & (1 << 1)) != 0;                              // test bit 1 for In-Position

            // 3) Update UI
            UpdateUI(() =>
            {
                // [0] Running Mode
                txtRunningMode.Text = mRunningMode.ToString();
                cbxRunningMode.SelectedIndex =
                    (mRunningMode >= 0 && mRunningMode < cbxRunningMode.Items.Count)
                        ? mRunningMode
                        : 0;

                // [1] Logic Position
                tbxLogicPos.Text = mPosLogic.ToString();

                // [2] Real Position
                tbxRealPos.Text = mPosReal.ToString();

                // [3] Logic Speed
                //tbxLogicSpeed.Text = Marshal.ReadInt64(statusPtr, 3 * sizeof(long)).ToString();

                // [4] Real Speed
                //tbxRealSpeed.Text = Marshal.ReadInt64(statusPtr, 4 * sizeof(long)).ToString();

                // [5] Logic Rotation Speed
                //tbxLogicRotSpeed.Text = Marshal.ReadInt64(statusPtr, 5 * sizeof(long)).ToString();

                // [6] Real Rotation Speed
                //tbxRealRotSpeed.Text = Marshal.ReadInt64(statusPtr, 6 * sizeof(long)).ToString();

                // [7] Program Step
                //tbxProgramStep.Text = Marshal.ReadInt64(statusPtr, 7 * sizeof(long)).ToString();

                // [8] Alarm
                long alarm = Marshal.ReadInt64(statusPtr, 8 * sizeof(long));
                txtAlarmStatus.Text = alarm.ToString();
                txtAlarmStatus.BackColor = alarm > 0 ? Color.Red : Color.White;

                // [9] Warning
                long warning = Marshal.ReadInt64(statusPtr, 9 * sizeof(long));
                txtWarning.Text = warning.ToString();
                txtWarning.BackColor = warning > 0 ? Color.Red : Color.White;

                // [10] Pin Input Status
                tbxPinInput.Text = Marshal.ReadInt64(statusPtr, 10 * sizeof(long)).ToString();

                // [11] Pin Output Status
                //tbxPinOutput.Text = Marshal.ReadInt64(statusPtr, 11 * sizeof(long)).ToString();

                // [12] Digital Input Status1
                tbxDI1.Text = Marshal.ReadInt64(statusPtr, 12 * sizeof(long)).ToString();

                // [13] Digital Input Status2
                tbxDI2.Text = Marshal.ReadInt64(statusPtr, 13 * sizeof(long)).ToString();

                // [14] Digital Input Status3
                tbxDI3.Text = Marshal.ReadInt64(statusPtr, 14 * sizeof(long)).ToString();

                // [15] Remote Output
                //tbxRemoteOutput.Text = Marshal.ReadInt64(statusPtr, 15 * sizeof(long)).ToString();

                // [16] Temperature
                //tbxTemperature.Text = Marshal.ReadInt64(statusPtr, 16 * sizeof(long)).ToString();

                // [17] Load Factor
                //tbxLoadFactor.Text = Marshal.ReadInt64(statusPtr, 17 * sizeof(long)).ToString();

                // [18] Operation State H
                //tbxOpStateH.Text = opStateH.ToString();

                // [19] Operation State L
                //tbxOpStateL.Text = Marshal.ReadInt64(statusPtr, 19 * sizeof(long)).ToString();

                // In-Position (extracted from Operation State H bit 1)
                tbxInPosition.Text = mInPosition.ToString();
                tbxInPosition.BackColor = mInPosition ? Color.White : Color.Red;

                // Servo Enable (extracted from Operation State H bit 9)
                bool servoOn = (opStateH & (1 << 9)) != 0;
                tbxServoOnOff.Text = servoOn ? "On" : "Off";
                tbxServoOnOff.BackColor = servoOn ? Color.White : Color.Red;
            });
        }

        //-------------------------------------------------------------------------------
        // description : Read parameters for "GetMotionStatus" monitoring group
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void GetMotionStatus()
        {
            if (pAxisHandle == IntPtr.Zero)
            {
                throw new InvalidOperationException("Invalid SDK handle.");
            }

            IntPtr statusPtr;
            int result = acsMotion.acs_getMotionStatus(pAxisHandle, out statusPtr);

            Console.WriteLine($"Result: {result}");
            if (result != acs_return.AC_OK)
            {
                Console.WriteLine("GetMotionStatus failed.");
                return;
            }

            long[] statusBuffer = new long[8];
            for (int i = 0; i < 8; i++)
            {
                statusBuffer[i] = Marshal.ReadInt64(statusPtr, i * sizeof(long));
            }

            Console.WriteLine("Status Buffer:");
            foreach (var status in statusBuffer)
            {
                Console.WriteLine(status);
            }
        }

        //-------------------------------------------------------------------------------
        // description : Read parameters for "GetIOAxisStatus" monitoring group
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void GetIOAxisStatus()
        {
            if (pAxisHandle == IntPtr.Zero)
                throw new InvalidOperationException("Invalid SDK handle.");

            // 1) Call native function to get pointer to 12-long IO axis status buffer
            IntPtr statusPtr;
            int result = acsMotion.acs_getIOAxisStatus(pAxisHandle, out statusPtr);

            // 2) Print result code and check for errors
            Console.WriteLine($"Result: {result}");
            if (result != acs_return.AC_OK)
            {
                Console.WriteLine("GetIOAxisStatus failed.");
                return;
            }

            // 3) Read and print each of the 12 Int64 values directly
            Console.WriteLine("Status Buffer:");
            for (int i = 0; i < 12; i++)
            {
                long value = Marshal.ReadInt64(statusPtr, i * sizeof(long));
                Console.WriteLine($"[{i}] = {value}");
            }
        }

        //-------------------------------------------------------------------------------
        // description : Read positional parameters
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void GetPositions()
        {
            if (pAxisHandle == IntPtr.Zero)
            {
                throw new InvalidOperationException("Invalid SDK handle.");
            }

            int retLogic = acsMotion.acs_getLogicPosition(pAxisHandle, ref mPosLogic);
            int retReal = acsMotion.acs_getRealPosition(pAxisHandle, ref mPosReal);

            if (retLogic == acs_return.AC_OK || retReal == acs_return.AC_OK)
            {
                UpdateUI(() =>
                {
                    tbxLogicPos.Text = mPosLogic.ToString();
                    tbxRealPos.Text = mPosReal.ToString();
                });
            }
        }

        //-------------------------------------------------------------------------------
        // description : Get input status
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void GetPinAndDigitalInputs()
        {
            if (pAxisHandle == IntPtr.Zero)
            {
                throw new InvalidOperationException("Invalid SDK handle.");
            }

            int status1 = 0, status2 = 0, status3 = 0, status4 = 0;

            int retPin = acsMotion.acs_getPinInput(pAxisHandle, ref status1);
            int retDI1 = acsMotion.acs_getDigitalInput(pAxisHandle, 1, ref status2);
            int retDI2 = acsMotion.acs_getDigitalInput(pAxisHandle, 2, ref status3);
            int retDI3 = acsMotion.acs_getDigitalInput(pAxisHandle, 3, ref status4);
            int retMode = acsMotion.acs_getRunningMode(pAxisHandle, ref mRunningMode);

            if (retPin == acs_return.AC_OK || retDI1 == acs_return.AC_OK || retDI3 == acs_return.AC_OK || retMode == acs_return.AC_OK)
            {
                UpdateUI(() =>
                {
                    txtRunningMode.Text = $"{mRunningMode}";
                    cbxRunningMode.SelectedIndex = (mRunningMode >= 0 && mRunningMode < cbxRunningMode.Items.Count) ? mRunningMode : 0;
                    tbxPinInput.Text = $"{status1}";
                    tbxDI1.Text = $"{status2}";
                    tbxDI2.Text = $"{status3}";
                    tbxDI3.Text = $"{status4}";
                });
            }
        }

        //-------------------------------------------------------------------------------
        // description : Get alarm/warning status
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void GetAlarmAndWarningStatuses()
        {
            if (pAxisHandle == IntPtr.Zero)
            {
                addEvent("Invalid SDK handle.");
                return;
            }

            int alarmStatus = 0, warning = 0;

            try
            {
                int retAlarm = acsMotion.acs_getDriveAlarmStatus(pAxisHandle, ref alarmStatus, ref warning);

                if (retAlarm == acs_return.AC_OK)
                {
                    UpdateUI(() =>
                    {
                        txtAlarmStatus.Text = $"{alarmStatus}";
                        txtWarning.Text = $"{warning}";
                        txtAlarmStatus.BackColor = alarmStatus > 0 ? Color.Red : Color.White;
                        txtWarning.BackColor = warning > 0 ? Color.Red : Color.White;
                    });
                }
            }
            catch (AccessViolationException ex)
            {
                addEvent($"Access violation error: {ex.Message}");
            }
            catch (Exception ex)
            {
                addEvent($"Error while getting alarm and warning statuses: {ex.Message}");
            }
        }

        //-------------------------------------------------------------------------------
        // description : Get InPosition status
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void GetInPositionStatus()
        {
            bool inPos;
            int rc = acsMotion.acs_getInPosition(pAxisHandle, out inPos);
            if (rc == acs_return.AC_OK)
            {
                UpdateUI(() =>
                {
                    tbxInPosition.Text = inPos.ToString();
                    tbxInPosition.BackColor = inPos ? Color.White : Color.Red;
                    tbxInPosition.ForeColor = inPos ? Color.Black : Color.White;
                });
            }
            else
            {
                // handle error...
            }
        }

        //-------------------------------------------------------------------------------
        // description : Get ServoEnable status
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void GetServoEnableStatus()
        {
            bool bServoEnabled;
            if (acsMotion.acs_getServoEnable(pAxisHandle, out bServoEnabled)
                == acs_return.AC_OK)
            {
                UpdateUI(() =>
                {
                    tbxServoOnOff.Text = bServoEnabled ? "On" : "Off";
                    tbxServoOnOff.BackColor = bServoEnabled ? Color.White : Color.Red;
                    tbxServoOnOff.ForeColor = bServoEnabled ? Color.Black : Color.White;
                });
            }
        }

        //-------------------------------------------------------------------------------
        // description : Build and start a simple program after acs_setProgramCommand (INC, END)
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void acs_setProgramCommand()
        {
            // Set INC command
            TProgData progData_INC = new TProgData
            {
                command = ACSMotion_API_Loader.CommandType.CMD_INC,    // Command type: INC
                info = new CommandUnion
                {
                    motion = new MotionCommand
                    {
                        Position = 10000,        // position to move to
                        StartSpeedLev = 6,       // user-defined level
                        StartSpeed = 100,        // start speed
                        MaxSpeedLev = 6,         // user-defined level
                        MaxSpeed = 1000,         // maximum speed
                        AccelTimeLev = 6,        // user-defined level
                        AccelTime = 100,         // acceleration time
                        DecelTimeLev = 6,        // user-defined level
                        DecelTime = 100,         // deceleration time
                        SCurveEnable = 0,        // S-curve on/off
                        SCurveAccDecTime = 100,  // S-curve acc/dec time
                        ContinueEnable = 0       // continuous-operation flag
                    }
                }
            };

            // Write INC command
            int result = acsMotion.acs_setProgramCommand(pAxisHandle, 0, ref progData_INC); // Step 0, INC

            TProgData progData_END = new TProgData
            {
                command = ACSMotion_API_Loader.CommandType.CMD_END, // Command type: END
                                                                    // END requires no additional fields
            };

            // Write END command
            result = acsMotion.acs_setProgramCommand(pAxisHandle, 1, ref progData_END); // Step 1, END

            if (result == acs_return.AC_OK)
            {
                ACSMotionSDK.acs_setStartProgramMode(pAxisHandle);  // Start program mode
            }
        }

        //-------------------------------------------------------------------------------
        // description : Toggle UI when InPosition becomes true
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void timerInPosition_Tick(object sender, EventArgs e)
        {
            if (mInPosition)
            {
                setConnectedUI(true);
                timerInPosition.Enabled = false;
            }
        }

        //-------------------------------------------------------------------------------
        // description : Search button handler
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void btnSearch_Click(object sender, EventArgs e)
        {
            // verify SDK is loaded
            if (acsMotion == null)
            {
                MessageBox.Show("Load the SDK first.");
                return;
            }

            if (isSearching)
            {
                MessageBox.Show("Search is already in progress.");
                return;
            }

            try
            {
                if (deviceInfoCollection.Count > 0)
                {
                    deviceInfoCollection.Clear();
                    UpdateUI(() => listViewDeviceModels.Items.Clear());
                }

                lblStatus.Text = "Searching...";
                progressBar.Value = 0;
                progressBar.Style = ProgressBarStyle.Marquee;

                // disable SDK Load while searching
                btnSDKLoad.Enabled = false;

                searchTimer.Start();
            }
            catch (Exception ex)
            {
                addEvent($"Error starting search: {ex.Message}");
                MessageBox.Show($"Cannot start search: {ex.Message}");

                // re-enable button on error
                btnSDKLoad.Enabled = true;
            }
        }

        //-------------------------------------------------------------------------------
        // description : Start SDK acs_searchDevice from search timer
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void SearchTimer_Tick(object sender, EventArgs e)
        {
            searchTimer.Stop();

            try
            {
                // check SDK is initialized
                if (acsMotion == null)
                {
                    UpdateUI(() => {
                        addEvent("SDK is not initialized.");
                        lblStatus.Text = "Search failed - SDK not initialized";
                        isSearching = false;
                        btnSDKLoad.Enabled = true;
                    });
                    return;
                }

                // ensure callback is valid
                if (callbackResult == null)
                {
                    callbackResult = new DoOnMsgResult(OnMsgResult);
                }

                isSearching = true;

                // start timeout timer (if added)
                if (searchTimeoutTimer != null)
                {
                    searchTimeoutTimer.Start();
                }

                // start search
                ACSMotionSDK.acs_searchDevice(callbackResult);

                UpdateUI(() => {
                    addEvent("Device search started");
                });
            }
            catch (AccessViolationException ex)
            {
                UpdateUI(() => {
                    addEvent($"Access violation: {ex.Message}");
                    lblStatus.Text = "Search failed - access violation";
                    isSearching = false;
                    btnSDKLoad.Enabled = true;
                    if (searchTimeoutTimer != null)
                        searchTimeoutTimer.Stop();
                });
            }
            catch (Exception ex)
            {
                UpdateUI(() => {
                    addEvent($"Error while starting search: {ex.Message}");
                    lblStatus.Text = "Search failed";
                    isSearching = false;
                    btnSDKLoad.Enabled = true;
                    if (searchTimeoutTimer != null)
                        searchTimeoutTimer.Stop();
                });
            }
        }

        //-------------------------------------------------------------------------------
        // description : Search callback message (JSON string)
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private int OnMsgResult(string aJsonMsg)
        {
            try
            {
                // strong null check
                if (string.IsNullOrEmpty(aJsonMsg))
                    return acs_return.AC_OK;

                _searchJsonQueue.Enqueue(aJsonMsg);

                // call DrainSearchQueue on UI thread if possible
                if (this.IsHandleCreated && !this.IsDisposed && !cancellationTokenSource.Token.IsCancellationRequested)
                {
                    BeginInvoke((Action)DrainSearchQueue);
                }
            }
            catch (Exception ex)
            {
                // log but don't throw
                System.Diagnostics.Debug.WriteLine($"OnMsgResult error: {ex.Message}");

                try
                {
                    if (this.IsHandleCreated && !this.IsDisposed)
                    {
                        BeginInvoke((Action)(() => addEvent($"Callback error: {ex.Message}")));
                    }
                }
                catch
                {
                    // ignore UI update failure
                }
            }
            return acs_return.AC_OK;
        }

        //-------------------------------------------------------------------------------
        // description : Drain and process the search JSON queue
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void DrainSearchQueue()
        {
            string json;
            bool searchCompleted = false;

            while (_searchJsonQueue.TryDequeue(out json))
            {
                try
                {
                    // debug: show received JSON
                    addEvent($"Received JSON: {json}");

                    using (var sr = new StringReader(json))
                    using (var reader = new Newtonsoft.Json.JsonTextReader(sr))
                    {
                        bool isCompleted = false;
                        var devices = ParseDevices(reader, ref isCompleted);

                        // debug: show isCompleted flag
                        addEvent($"isCompleted flag: {isCompleted}");

                        foreach (var device in devices)
                        {
                            deviceInfoCollection.Add(device);
                            addEvent($"Device added: IP={device.Property.Ip}, Port={device.Property.Port}, Model={device.Property.ModelName}");
                        }

                        if (isCompleted)
                        {
                            lblStatus.Text = "Search complete.";
                            progressBar.Style = ProgressBarStyle.Continuous;
                            progressBar.Value = 100;
                            searchCompleted = true;
                            addEvent("Search complete flag set");
                        }
                        else
                        {
                            progressBar.Value = Math.Min(progressBar.Value + 10, 100);
                        }
                    }
                }
                catch (Exception ex)
                {
                    addEvent($"Device parsing error: {ex.Message}");
                }
            }

            // finalize UI state on completion
            if (searchCompleted)
            {
                addEvent("Search complete - updating state");
                isSearching = false;
                btnSDKLoad.Enabled = true;
                searchTimeoutTimer.Stop(); // stop timeout timer
                addEvent("SDK Load button enabled");
            }
        }

        //-------------------------------------------------------------------------------
        // description : deviceInfoCollection change handler
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void DeviceCollection_CollectionChanged(object sender, System.Collections.Specialized.NotifyCollectionChangedEventArgs e)
        {
            if (e.Action == System.Collections.Specialized.NotifyCollectionChangedAction.Add)
            {
                foreach (DeviceInfo device in e.NewItems)
                {
                    if (listViewDeviceModels.InvokeRequired)
                    {
                        listViewDeviceModels.Invoke(new Action<DeviceInfo>(AddDeviceToListView), device);
                    }
                    else
                    {
                        AddDeviceToListView(device);
                    }
                }
            }
        }

        //-------------------------------------------------------------------------------
        // description : Add an item to listViewDeviceModels
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void AddDeviceToListView(DeviceInfo device)
        {
            ListViewItem item = new ListViewItem(device.Property.Ip); // add IP address
            item.SubItems.Add(device.Property.Port.ToString()); // add port
            item.Tag = device;
            listViewDeviceModels.Items.Add(item);
        }

        //-------------------------------------------------------------------------------
        // description : listViewDeviceModels selection handler
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void listViewDeviceModels_SelectedIndexChanged(object sender, EventArgs e)
        {
            if (listViewDeviceModels.SelectedItems.Count > 0)
            {
                ListViewItem selectedItem = listViewDeviceModels.SelectedItems[0];
                DeviceInfo selectedDevice = (DeviceInfo)selectedItem.Tag;
                tbxIPAddr.Text = selectedDevice.Property.Ip;
                tbxPort.Text = selectedDevice.Property.Port.ToString();
            }
        }

        //-------------------------------------------------------------------------------
        // description : Parse device list from JSON reader
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private IEnumerable<DeviceInfo> ParseDevices(JsonTextReader reader, ref bool isCompleted)
        {
            var devices = new List<DeviceInfo>();
            var serializer = new JsonSerializer();

            while (reader.Read())
            {
                if (reader.TokenType != JsonToken.StartObject) continue;

                var jObject = JObject.Load(reader);
                var device = ParseDeviceInfo(jObject, ref isCompleted);

                if (device != null)
                {
                    devices.Add(device);
                }
            }

            return devices;
        }

        //-------------------------------------------------------------------------------
        // description : Parse one DeviceInfo object
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private DeviceInfo ParseDeviceInfo(JObject jObject, ref bool isCompleted)
        {
            var result = jObject["result"];
            if (result == null) return null;

            var description = result["description"]?.ToString();

            // debug: show description
            addEvent($"Search response description: {description}");

            if (description == "finish")
            {
                isCompleted = true;
                addEvent("Search completion signal received (finish)");
                return null;
            }

            if (description != "found device")
            {
                return null;
            }

            var device = new DeviceInfo
            {
                Message = jObject["message"]?.ToString(),
                Description = description
            };

            var propertyToken = result["property"];
            if (propertyToken != null)
            {
                device.Property = ParseDeviceProperty(propertyToken);
            }

            return device;
        }

        //-------------------------------------------------------------------------------
        // description : Parse DeviceProperty object
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private DeviceProperty ParseDeviceProperty(JToken propertyToken)
        {
            var property = new DeviceProperty();

            foreach (var prop in propertyToken.Children<JProperty>())
            {
                switch (prop.Name.ToLowerInvariant())
                {
                    case "adapter":
                        property.Adapter = ParseAdapter(prop.Value);
                        break;
                    case "broadcastversion":
                        property.BroadcastVersion = prop.Value.Value<int>();
                        break;
                    case "fpgaversion":
                        property.FpgaVersion = prop.Value.ToString();
                        break;
                    case "fwversion":
                        property.FirmwareVersion = prop.Value.ToString();
                        break;
                    case "gateway":
                        property.Gateway = prop.Value.ToString();
                        break;
                    case "hwversion":
                        property.HwVersion = prop.Value.ToString();
                        break;
                    case "inuse":
                        property.InUse = prop.Value.Value<int>();
                        break;
                    case "ip":
                        property.Ip = prop.Value.ToString();
                        break;
                    case "mac":
                        property.Mac = prop.Value.ToString();
                        break;
                    case "modelname":
                        property.ModelName = prop.Value.ToString();
                        break;
                    case "port":
                        property.Port = prop.Value.Value<int>();
                        break;
                    case "subnetmask":
                        property.SubnetMask = prop.Value.ToString();
                        break;
                }
            }

            return property;
        }

        //-------------------------------------------------------------------------------
        // description : Parse Adapter object
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private Adapter ParseAdapter(JToken adapterToken)
        {
            var adapter = new Adapter();

            foreach (var prop in adapterToken.Children<JProperty>())
            {
                switch (prop.Name.ToLowerInvariant())
                {
                    case "dhcp enabled":
                        adapter.DhcpEnabled = prop.Value.Value<int>();
                        break;
                    case "gateway":
                        adapter.Gateway = prop.Value.ToString();
                        break;
                    case "ip":
                        adapter.Ip = prop.Value.ToString();
                        break;
                    case "subnetmask":
                        adapter.SubnetMask = prop.Value.ToString();
                        break;
                }
            }

            return adapter;
        }

        //-------------------------------------------------------------------------------
        // description : Show alarm/warning status (button)
        // argument    : 
        // return      : 
        //-------------------------------------------------------------------------------
        private void btnStatus_Click(object sender, EventArgs e)
        {
            int ret;
            int alarm = 0;
            int warning = 0;
            ret = ACSMotionSDK.acs_getDriveAlarmStatus(pAxisHandle, ref alarm, ref warning);

            addEvent(string.Format("IO Status : alarm-{0}, warning-{1}", alarm, warning));
        }
    }


    //-------------------------------------------------------------------------------
    // description : Model: search device info
    // argument    : 
    // return      : 
    //-------------------------------------------------------------------------------
    public class DeviceInfo
    {
        public string Message { get; set; }
        public string Description { get; set; }
        public DeviceProperty Property { get; set; } = new DeviceProperty();
    }

    //-------------------------------------------------------------------------------
    // description : Device property model
    // argument    : 
    // return      : 
    //-------------------------------------------------------------------------------
    public class DeviceProperty
    {
        public Adapter Adapter { get; set; } = new Adapter();
        public int BroadcastVersion { get; set; }
        public string FpgaVersion { get; set; }
        public string FirmwareVersion { get; set; }
        public string Gateway { get; set; }
        public string HwVersion { get; set; }
        public int InUse { get; set; }
        public string Ip { get; set; }
        public string Mac { get; set; }
        public string ModelName { get; set; }
        public int Port { get; set; }
        public string SubnetMask { get; set; }
    }

    //-------------------------------------------------------------------------------
    // description : Network adapter model
    // argument    : 
    // return      : 
    //-------------------------------------------------------------------------------
    public class Adapter
    {
        public int DhcpEnabled { get; set; }
        public string Gateway { get; set; }
        public string Ip { get; set; }
        public string SubnetMask { get; set; }
    }

    //-------------------------------------------------------------------------------
    // description : Parameter read response model (types int16/int32)
    // argument    : 
    // return      : 
    //-------------------------------------------------------------------------------
    public class CommResponse
    {
        public string message { get; set; }
        public List<ResponseItem> response { get; set; }
        public int result { get; set; }
    }

    public class ResponseItem
    {
        public string category { get; set; }
        public int function { get; set; }
        public string parameter { get; set; }
        [JsonProperty("parameter address")]
        public int parameter_address { get; set; }
        public int result { get; set; }
        public int type { get; set; }
        [JsonProperty("unit address")]
        public int unit_address { get; set; }

        // make 'value' object to allow strings, numbers, etc.
        public object value { get; set; }

        [JsonProperty("bitList")]
        public Dictionary<string, int> bitList { get; set; }

        [JsonProperty("valueList")]
        public string valueList { get; set; }
    }

}
