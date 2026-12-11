using System.Drawing;
using System.Windows.Forms;

namespace ACSMotionTest
{
    partial class FormMain
    {
        /// <summary>
        ///  Required designer variable.
        /// </summary>
        private System.ComponentModel.IContainer components = null;

        /// <summary>
        ///  Clean up any resources being used.
        /// </summary>
        /// <param name="disposing">true if managed resources should be disposed; otherwise, false.</param>
        protected override void Dispose(bool disposing)
        {
            if (disposing && (components != null))
            {
                components.Dispose();
            }
            base.Dispose(disposing);
        }

        #region Windows Form Designer generated code

        /// <summary>
        ///  Required method for Designer support - do not modify
        ///  the contents of this method with the code editor.
        /// </summary>
        private void InitializeComponent()
        {
            this.components = new System.ComponentModel.Container();
            this.panel2 = new System.Windows.Forms.Panel();
            this.btnSearch = new System.Windows.Forms.Button();
            this.label30 = new System.Windows.Forms.Label();
            this.tbxInterval = new System.Windows.Forms.TextBox();
            this.lbTimer = new System.Windows.Forms.Label();
            this.btnConnect = new System.Windows.Forms.Button();
            this.label26 = new System.Windows.Forms.Label();
            this.tbxPort = new System.Windows.Forms.TextBox();
            this.btnDisconnect = new System.Windows.Forms.Button();
            this.tbxIPAddr = new System.Windows.Forms.TextBox();
            this.label1 = new System.Windows.Forms.Label();
            this.btnSDKLoad = new System.Windows.Forms.Button();
            this.lbSDKVer = new System.Windows.Forms.Label();
            this.lbxMessage = new System.Windows.Forms.ListBox();
            this.contextMenuStrip1 = new System.Windows.Forms.ContextMenuStrip(this.components);
            this.copyToolStripMenuItem = new System.Windows.Forms.ToolStripMenuItem();
            this.toolStripMenuItem1 = new System.Windows.Forms.ToolStripMenuItem();
            this.btnGetDeviceInfo = new System.Windows.Forms.Button();
            this.cbxServoEnabled = new System.Windows.Forms.CheckBox();
            this.btnCW = new System.Windows.Forms.Button();
            this.btnCCW = new System.Windows.Forms.Button();
            this.btnIncPos = new System.Windows.Forms.Button();
            this.btnAbsPos = new System.Windows.Forms.Button();
            this.timerPos = new System.Windows.Forms.Timer(this.components);
            this.btnHome = new System.Windows.Forms.Button();
            this.btnIO = new System.Windows.Forms.Button();
            this.btnProgramStep = new System.Windows.Forms.Button();
            this.btnReadParameter = new System.Windows.Forms.Button();
            this.btnWriteParameter = new System.Windows.Forms.Button();
            this.tbxCWStartSpeed = new System.Windows.Forms.TextBox();
            this.tbxCWMaxSpeed = new System.Windows.Forms.TextBox();
            this.tbxCWDecelTime = new System.Windows.Forms.TextBox();
            this.tbxCWAccelTime = new System.Windows.Forms.TextBox();
            this.label2 = new System.Windows.Forms.Label();
            this.label3 = new System.Windows.Forms.Label();
            this.label4 = new System.Windows.Forms.Label();
            this.label5 = new System.Windows.Forms.Label();
            this.label6 = new System.Windows.Forms.Label();
            this.label7 = new System.Windows.Forms.Label();
            this.label8 = new System.Windows.Forms.Label();
            this.label9 = new System.Windows.Forms.Label();
            this.tbxCCWDecelTime = new System.Windows.Forms.TextBox();
            this.tbxCCWAccelTime = new System.Windows.Forms.TextBox();
            this.tbxCCWMaxSpeed = new System.Windows.Forms.TextBox();
            this.tbxCCWStartSpeed = new System.Windows.Forms.TextBox();
            this.btnStopSlow = new System.Windows.Forms.Button();
            this.label10 = new System.Windows.Forms.Label();
            this.label11 = new System.Windows.Forms.Label();
            this.label12 = new System.Windows.Forms.Label();
            this.label13 = new System.Windows.Forms.Label();
            this.tbxIncDecelTime = new System.Windows.Forms.TextBox();
            this.tbxIncAccelTime = new System.Windows.Forms.TextBox();
            this.tbxIncMaxSpeed = new System.Windows.Forms.TextBox();
            this.tbxIncStartSpeed = new System.Windows.Forms.TextBox();
            this.label14 = new System.Windows.Forms.Label();
            this.label15 = new System.Windows.Forms.Label();
            this.label16 = new System.Windows.Forms.Label();
            this.label17 = new System.Windows.Forms.Label();
            this.tbxAbsDecelTime = new System.Windows.Forms.TextBox();
            this.tbxAbsAccelTime = new System.Windows.Forms.TextBox();
            this.tbxAbsMaxSpeed = new System.Windows.Forms.TextBox();
            this.tbxAbsStartSpeed = new System.Windows.Forms.TextBox();
            this.label18 = new System.Windows.Forms.Label();
            this.tbxIncPos = new System.Windows.Forms.TextBox();
            this.label19 = new System.Windows.Forms.Label();
            this.tbxAbsPos = new System.Windows.Forms.TextBox();
            this.label20 = new System.Windows.Forms.Label();
            this.tbxLogicPos = new System.Windows.Forms.TextBox();
            this.label21 = new System.Windows.Forms.Label();
            this.tbxRealPos = new System.Windows.Forms.TextBox();
            this.label22 = new System.Windows.Forms.Label();
            this.tbxPinInput = new System.Windows.Forms.TextBox();
            this.label23 = new System.Windows.Forms.Label();
            this.tbxDI1 = new System.Windows.Forms.TextBox();
            this.label24 = new System.Windows.Forms.Label();
            this.tbxDI2 = new System.Windows.Forms.TextBox();
            this.label25 = new System.Windows.Forms.Label();
            this.tbxDI3 = new System.Windows.Forms.TextBox();
            this.btnEmgStop = new System.Windows.Forms.Button();
            this.btnCCWJog = new System.Windows.Forms.Button();
            this.btnCWJog = new System.Windows.Forms.Button();
            this.textBox1 = new System.Windows.Forms.TextBox();
            this.textBox2 = new System.Windows.Forms.TextBox();
            this.textBox3 = new System.Windows.Forms.TextBox();
            this.textBox4 = new System.Windows.Forms.TextBox();
            this.textBox5 = new System.Windows.Forms.TextBox();
            this.textBox6 = new System.Windows.Forms.TextBox();
            this.textBox7 = new System.Windows.Forms.TextBox();
            this.cbxHomeSearch = new System.Windows.Forms.ComboBox();
            this.btnReset = new System.Windows.Forms.Button();
            this.btnAlarmReset = new System.Windows.Forms.Button();
            this.label27 = new System.Windows.Forms.Label();
            this.txtWarning = new System.Windows.Forms.TextBox();
            this.label28 = new System.Windows.Forms.Label();
            this.txtAlarmStatus = new System.Windows.Forms.TextBox();
            this.btnStatus = new System.Windows.Forms.Button();
            this.tbxInPosition = new System.Windows.Forms.TextBox();
            this.btnClearPos = new System.Windows.Forms.Button();
            this.label29 = new System.Windows.Forms.Label();
            this.txtRunningMode = new System.Windows.Forms.TextBox();
            this.timerInPosition = new System.Windows.Forms.Timer(this.components);
            this.cbxRunningMode = new System.Windows.Forms.ComboBox();
            this.listViewDeviceModels = new System.Windows.Forms.ListView();
            this.lblStatus = new System.Windows.Forms.Label();
            this.progressBar = new System.Windows.Forms.ProgressBar();
            this.label31 = new System.Windows.Forms.Label();
            this.tbxServoOnOff = new System.Windows.Forms.TextBox();
            this.btnRunningMode = new System.Windows.Forms.Button();
            this.panel2.SuspendLayout();
            this.contextMenuStrip1.SuspendLayout();
            this.SuspendLayout();
            // 
            // panel2
            // 
            this.panel2.Controls.Add(this.btnSearch);
            this.panel2.Controls.Add(this.label30);
            this.panel2.Controls.Add(this.tbxInterval);
            this.panel2.Controls.Add(this.lbTimer);
            this.panel2.Controls.Add(this.btnConnect);
            this.panel2.Controls.Add(this.label26);
            this.panel2.Controls.Add(this.tbxPort);
            this.panel2.Controls.Add(this.btnDisconnect);
            this.panel2.Controls.Add(this.tbxIPAddr);
            this.panel2.Controls.Add(this.label1);
            this.panel2.Controls.Add(this.btnSDKLoad);
            this.panel2.Controls.Add(this.lbSDKVer);
            this.panel2.Dock = System.Windows.Forms.DockStyle.Top;
            this.panel2.Location = new System.Drawing.Point(0, 0);
            this.panel2.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.panel2.Name = "panel2";
            this.panel2.Padding = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.panel2.Size = new System.Drawing.Size(914, 50);
            this.panel2.TabIndex = 1;
            // 
            // btnSearch
            // 
            this.btnSearch.Location = new System.Drawing.Point(5, 26);
            this.btnSearch.Name = "btnSearch";
            this.btnSearch.Size = new System.Drawing.Size(129, 20);
            this.btnSearch.TabIndex = 12;
            this.btnSearch.Text = "Search";
            this.btnSearch.UseVisualStyleBackColor = true;
            this.btnSearch.Click += new System.EventHandler(this.btnSearch_Click);
            // 
            // label30
            // 
            this.label30.AutoSize = true;
            this.label30.Location = new System.Drawing.Point(726, 30);
            this.label30.Name = "label30";
            this.label30.Size = new System.Drawing.Size(73, 12);
            this.label30.TabIndex = 11;
            this.label30.Text = "Interval(ms)";
            this.label30.TextAlign = System.Drawing.ContentAlignment.MiddleLeft;
            // 
            // tbxInterval
            // 
            this.tbxInterval.Location = new System.Drawing.Point(799, 26);
            this.tbxInterval.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.tbxInterval.Name = "tbxInterval";
            this.tbxInterval.Size = new System.Drawing.Size(42, 21);
            this.tbxInterval.TabIndex = 10;
            this.tbxInterval.Text = "100";
            // 
            // lbTimer
            // 
            this.lbTimer.Anchor = ((System.Windows.Forms.AnchorStyles)(((System.Windows.Forms.AnchorStyles.Top | System.Windows.Forms.AnchorStyles.Bottom) 
            | System.Windows.Forms.AnchorStyles.Left)));
            this.lbTimer.AutoSize = true;
            this.lbTimer.Location = new System.Drawing.Point(868, 29);
            this.lbTimer.Name = "lbTimer";
            this.lbTimer.Size = new System.Drawing.Size(11, 12);
            this.lbTimer.TabIndex = 9;
            this.lbTimer.Text = "0";
            this.lbTimer.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // btnConnect
            // 
            this.btnConnect.Location = new System.Drawing.Point(139, 26);
            this.btnConnect.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.btnConnect.Name = "btnConnect";
            this.btnConnect.Size = new System.Drawing.Size(111, 20);
            this.btnConnect.TabIndex = 8;
            this.btnConnect.Text = "Connect";
            this.btnConnect.UseVisualStyleBackColor = true;
            this.btnConnect.Click += new System.EventHandler(this.btnConnect_Click);
            // 
            // label26
            // 
            this.label26.Anchor = ((System.Windows.Forms.AnchorStyles)(((System.Windows.Forms.AnchorStyles.Top | System.Windows.Forms.AnchorStyles.Bottom) 
            | System.Windows.Forms.AnchorStyles.Left)));
            this.label26.AutoSize = true;
            this.label26.Location = new System.Drawing.Point(802, 8);
            this.label26.Name = "label26";
            this.label26.Size = new System.Drawing.Size(96, 12);
            this.label26.TabIndex = 7;
            this.label26.Text = "build 2024/11/06";
            this.label26.TextAlign = System.Drawing.ContentAlignment.MiddleLeft;
            // 
            // tbxPort
            // 
            this.tbxPort.Location = new System.Drawing.Point(414, 28);
            this.tbxPort.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.tbxPort.Name = "tbxPort";
            this.tbxPort.Size = new System.Drawing.Size(49, 21);
            this.tbxPort.TabIndex = 6;
            this.tbxPort.Text = "502";
            // 
            // btnDisconnect
            // 
            this.btnDisconnect.Location = new System.Drawing.Point(480, 26);
            this.btnDisconnect.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.btnDisconnect.Name = "btnDisconnect";
            this.btnDisconnect.Size = new System.Drawing.Size(111, 20);
            this.btnDisconnect.TabIndex = 5;
            this.btnDisconnect.Text = "Disconnect";
            this.btnDisconnect.UseVisualStyleBackColor = true;
            this.btnDisconnect.Click += new System.EventHandler(this.btnDisconnect_Click);
            // 
            // tbxIPAddr
            // 
            this.tbxIPAddr.Location = new System.Drawing.Point(325, 28);
            this.tbxIPAddr.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.tbxIPAddr.Name = "tbxIPAddr";
            this.tbxIPAddr.Size = new System.Drawing.Size(83, 21);
            this.tbxIPAddr.TabIndex = 4;
            this.tbxIPAddr.Text = "192.168.0.1";
            // 
            // label1
            // 
            this.label1.AutoSize = true;
            this.label1.Location = new System.Drawing.Point(256, 30);
            this.label1.Name = "label1";
            this.label1.Size = new System.Drawing.Size(67, 12);
            this.label1.TabIndex = 3;
            this.label1.Text = "IP Address";
            this.label1.TextAlign = System.Drawing.ContentAlignment.MiddleLeft;
            // 
            // btnSDKLoad
            // 
            this.btnSDKLoad.Location = new System.Drawing.Point(5, 5);
            this.btnSDKLoad.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.btnSDKLoad.Name = "btnSDKLoad";
            this.btnSDKLoad.Size = new System.Drawing.Size(129, 20);
            this.btnSDKLoad.TabIndex = 1;
            this.btnSDKLoad.Text = "SDK Load";
            this.btnSDKLoad.UseVisualStyleBackColor = true;
            this.btnSDKLoad.Click += new System.EventHandler(this.btnSDKLoad_Click);
            // 
            // lbSDKVer
            // 
            this.lbSDKVer.Anchor = ((System.Windows.Forms.AnchorStyles)(((System.Windows.Forms.AnchorStyles.Top | System.Windows.Forms.AnchorStyles.Bottom) 
            | System.Windows.Forms.AnchorStyles.Left)));
            this.lbSDKVer.AutoSize = true;
            this.lbSDKVer.Location = new System.Drawing.Point(140, 8);
            this.lbSDKVer.Name = "lbSDKVer";
            this.lbSDKVer.Size = new System.Drawing.Size(76, 12);
            this.lbSDKVer.TabIndex = 0;
            this.lbSDKVer.Text = "SDK Version";
            this.lbSDKVer.TextAlign = System.Drawing.ContentAlignment.MiddleLeft;
            // 
            // lbxMessage
            // 
            this.lbxMessage.ContextMenuStrip = this.contextMenuStrip1;
            this.lbxMessage.Dock = System.Windows.Forms.DockStyle.Bottom;
            this.lbxMessage.FormattingEnabled = true;
            this.lbxMessage.HorizontalScrollbar = true;
            this.lbxMessage.ItemHeight = 12;
            this.lbxMessage.Location = new System.Drawing.Point(0, 418);
            this.lbxMessage.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.lbxMessage.Name = "lbxMessage";
            this.lbxMessage.Size = new System.Drawing.Size(914, 112);
            this.lbxMessage.TabIndex = 2;
            // 
            // contextMenuStrip1
            // 
            this.contextMenuStrip1.Items.AddRange(new System.Windows.Forms.ToolStripItem[] {
            this.copyToolStripMenuItem,
            this.toolStripMenuItem1});
            this.contextMenuStrip1.Name = "contextMenuStrip1";
            this.contextMenuStrip1.Size = new System.Drawing.Size(103, 48);
            this.contextMenuStrip1.Text = "Copy";
            // 
            // copyToolStripMenuItem
            // 
            this.copyToolStripMenuItem.Name = "copyToolStripMenuItem";
            this.copyToolStripMenuItem.Size = new System.Drawing.Size(102, 22);
            this.copyToolStripMenuItem.Text = "Copy";
            this.copyToolStripMenuItem.Click += new System.EventHandler(this.copyToolStripMenuItem_Click);
            // 
            // toolStripMenuItem1
            // 
            this.toolStripMenuItem1.Name = "toolStripMenuItem1";
            this.toolStripMenuItem1.Size = new System.Drawing.Size(102, 22);
            this.toolStripMenuItem1.Text = "Clear";
            this.toolStripMenuItem1.Click += new System.EventHandler(this.clearToolStripMenuItem_Click);
            // 
            // btnGetDeviceInfo
            // 
            this.btnGetDeviceInfo.Location = new System.Drawing.Point(139, 58);
            this.btnGetDeviceInfo.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.btnGetDeviceInfo.Name = "btnGetDeviceInfo";
            this.btnGetDeviceInfo.Size = new System.Drawing.Size(112, 24);
            this.btnGetDeviceInfo.TabIndex = 3;
            this.btnGetDeviceInfo.Text = "get device info";
            this.btnGetDeviceInfo.UseVisualStyleBackColor = true;
            this.btnGetDeviceInfo.Click += new System.EventHandler(this.btnGetDeviceInfo_Click);
            // 
            // cbxServoEnabled
            // 
            this.cbxServoEnabled.AutoSize = true;
            this.cbxServoEnabled.Location = new System.Drawing.Point(143, 87);
            this.cbxServoEnabled.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.cbxServoEnabled.Name = "cbxServoEnabled";
            this.cbxServoEnabled.Size = new System.Drawing.Size(106, 16);
            this.cbxServoEnabled.TabIndex = 4;
            this.cbxServoEnabled.Text = "Servo Enabled";
            this.cbxServoEnabled.UseVisualStyleBackColor = true;
            this.cbxServoEnabled.Click += new System.EventHandler(this.cbxServoEnabled_CheckedChanged);
            // 
            // btnCW
            // 
            this.btnCW.Location = new System.Drawing.Point(140, 115);
            this.btnCW.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.btnCW.Name = "btnCW";
            this.btnCW.Size = new System.Drawing.Size(111, 18);
            this.btnCW.TabIndex = 5;
            this.btnCW.Text = "CW";
            this.btnCW.UseVisualStyleBackColor = true;
            this.btnCW.Click += new System.EventHandler(this.btnCW_Click);
            // 
            // btnCCW
            // 
            this.btnCCW.Location = new System.Drawing.Point(140, 138);
            this.btnCCW.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.btnCCW.Name = "btnCCW";
            this.btnCCW.Size = new System.Drawing.Size(111, 18);
            this.btnCCW.TabIndex = 6;
            this.btnCCW.Text = "CCW";
            this.btnCCW.UseVisualStyleBackColor = true;
            this.btnCCW.Click += new System.EventHandler(this.btnCCW_Click);
            // 
            // btnIncPos
            // 
            this.btnIncPos.Location = new System.Drawing.Point(140, 191);
            this.btnIncPos.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.btnIncPos.Name = "btnIncPos";
            this.btnIncPos.Size = new System.Drawing.Size(111, 18);
            this.btnIncPos.TabIndex = 8;
            this.btnIncPos.Text = "IncPos";
            this.btnIncPos.UseVisualStyleBackColor = true;
            this.btnIncPos.Click += new System.EventHandler(this.bnIncPos_Click);
            // 
            // btnAbsPos
            // 
            this.btnAbsPos.Location = new System.Drawing.Point(140, 168);
            this.btnAbsPos.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.btnAbsPos.Name = "btnAbsPos";
            this.btnAbsPos.Size = new System.Drawing.Size(111, 18);
            this.btnAbsPos.TabIndex = 7;
            this.btnAbsPos.Text = "AbsPos";
            this.btnAbsPos.UseVisualStyleBackColor = true;
            this.btnAbsPos.Click += new System.EventHandler(this.btnAbsPos_Click);
            // 
            // timerPos
            // 
            this.timerPos.Tick += new System.EventHandler(this.timerPos_Tick);
            // 
            // btnHome
            // 
            this.btnHome.Location = new System.Drawing.Point(143, 226);
            this.btnHome.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.btnHome.Name = "btnHome";
            this.btnHome.Size = new System.Drawing.Size(108, 22);
            this.btnHome.TabIndex = 9;
            this.btnHome.Text = "Home";
            this.btnHome.UseVisualStyleBackColor = true;
            this.btnHome.Click += new System.EventHandler(this.btnHome_Click);
            // 
            // btnIO
            // 
            this.btnIO.Location = new System.Drawing.Point(143, 252);
            this.btnIO.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.btnIO.Name = "btnIO";
            this.btnIO.Size = new System.Drawing.Size(108, 23);
            this.btnIO.TabIndex = 10;
            this.btnIO.Text = "IO Status";
            this.btnIO.UseVisualStyleBackColor = true;
            this.btnIO.Click += new System.EventHandler(this.btnIO_Click);
            // 
            // btnProgramStep
            // 
            this.btnProgramStep.Location = new System.Drawing.Point(143, 336);
            this.btnProgramStep.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.btnProgramStep.Name = "btnProgramStep";
            this.btnProgramStep.Size = new System.Drawing.Size(108, 22);
            this.btnProgramStep.TabIndex = 11;
            this.btnProgramStep.Text = "Program Step";
            this.btnProgramStep.UseVisualStyleBackColor = true;
            this.btnProgramStep.Visible = false;
            this.btnProgramStep.Click += new System.EventHandler(this.btnProgramStep_Click);
            // 
            // btnReadParameter
            // 
            this.btnReadParameter.Location = new System.Drawing.Point(143, 363);
            this.btnReadParameter.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.btnReadParameter.Name = "btnReadParameter";
            this.btnReadParameter.Size = new System.Drawing.Size(108, 22);
            this.btnReadParameter.TabIndex = 12;
            this.btnReadParameter.Text = "Parameter read";
            this.btnReadParameter.UseVisualStyleBackColor = true;
            this.btnReadParameter.Click += new System.EventHandler(this.btnReadParameter_Click);
            // 
            // btnWriteParameter
            // 
            this.btnWriteParameter.Location = new System.Drawing.Point(143, 390);
            this.btnWriteParameter.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.btnWriteParameter.Name = "btnWriteParameter";
            this.btnWriteParameter.Size = new System.Drawing.Size(108, 22);
            this.btnWriteParameter.TabIndex = 13;
            this.btnWriteParameter.Text = "Parameter write";
            this.btnWriteParameter.UseVisualStyleBackColor = true;
            this.btnWriteParameter.Click += new System.EventHandler(this.btnWriteParameter_Click);
            // 
            // tbxCWStartSpeed
            // 
            this.tbxCWStartSpeed.Location = new System.Drawing.Point(337, 115);
            this.tbxCWStartSpeed.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.tbxCWStartSpeed.Name = "tbxCWStartSpeed";
            this.tbxCWStartSpeed.Size = new System.Drawing.Size(53, 21);
            this.tbxCWStartSpeed.TabIndex = 14;
            this.tbxCWStartSpeed.Text = "100";
            // 
            // tbxCWMaxSpeed
            // 
            this.tbxCWMaxSpeed.Location = new System.Drawing.Point(469, 115);
            this.tbxCWMaxSpeed.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.tbxCWMaxSpeed.Name = "tbxCWMaxSpeed";
            this.tbxCWMaxSpeed.Size = new System.Drawing.Size(53, 21);
            this.tbxCWMaxSpeed.TabIndex = 15;
            this.tbxCWMaxSpeed.Text = "1000";
            // 
            // tbxCWDecelTime
            // 
            this.tbxCWDecelTime.Location = new System.Drawing.Point(729, 115);
            this.tbxCWDecelTime.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.tbxCWDecelTime.Name = "tbxCWDecelTime";
            this.tbxCWDecelTime.Size = new System.Drawing.Size(53, 21);
            this.tbxCWDecelTime.TabIndex = 17;
            this.tbxCWDecelTime.Text = "100";
            // 
            // tbxCWAccelTime
            // 
            this.tbxCWAccelTime.Location = new System.Drawing.Point(600, 115);
            this.tbxCWAccelTime.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.tbxCWAccelTime.Name = "tbxCWAccelTime";
            this.tbxCWAccelTime.Size = new System.Drawing.Size(53, 21);
            this.tbxCWAccelTime.TabIndex = 16;
            this.tbxCWAccelTime.Text = "100";
            // 
            // label2
            // 
            this.label2.AutoSize = true;
            this.label2.Location = new System.Drawing.Point(262, 118);
            this.label2.Name = "label2";
            this.label2.Size = new System.Drawing.Size(70, 12);
            this.label2.TabIndex = 18;
            this.label2.Text = "Start Speed";
            this.label2.TextAlign = System.Drawing.ContentAlignment.MiddleLeft;
            // 
            // label3
            // 
            this.label3.AutoSize = true;
            this.label3.Location = new System.Drawing.Point(396, 118);
            this.label3.Name = "label3";
            this.label3.Size = new System.Drawing.Size(70, 12);
            this.label3.TabIndex = 19;
            this.label3.Text = "Max Speed";
            this.label3.TextAlign = System.Drawing.ContentAlignment.MiddleLeft;
            // 
            // label4
            // 
            this.label4.AutoSize = true;
            this.label4.Location = new System.Drawing.Point(528, 118);
            this.label4.Name = "label4";
            this.label4.Size = new System.Drawing.Size(70, 12);
            this.label4.TabIndex = 20;
            this.label4.Text = "Accel Time";
            this.label4.TextAlign = System.Drawing.ContentAlignment.MiddleLeft;
            // 
            // label5
            // 
            this.label5.AutoSize = true;
            this.label5.Location = new System.Drawing.Point(659, 118);
            this.label5.Name = "label5";
            this.label5.Size = new System.Drawing.Size(70, 12);
            this.label5.TabIndex = 21;
            this.label5.Text = "Decel Time";
            this.label5.TextAlign = System.Drawing.ContentAlignment.MiddleLeft;
            // 
            // label6
            // 
            this.label6.AutoSize = true;
            this.label6.Location = new System.Drawing.Point(660, 141);
            this.label6.Name = "label6";
            this.label6.Size = new System.Drawing.Size(70, 12);
            this.label6.TabIndex = 29;
            this.label6.Text = "Decel Time";
            this.label6.TextAlign = System.Drawing.ContentAlignment.MiddleLeft;
            // 
            // label7
            // 
            this.label7.AutoSize = true;
            this.label7.Location = new System.Drawing.Point(529, 141);
            this.label7.Name = "label7";
            this.label7.Size = new System.Drawing.Size(70, 12);
            this.label7.TabIndex = 28;
            this.label7.Text = "Accel Time";
            this.label7.TextAlign = System.Drawing.ContentAlignment.MiddleLeft;
            // 
            // label8
            // 
            this.label8.AutoSize = true;
            this.label8.Location = new System.Drawing.Point(397, 141);
            this.label8.Name = "label8";
            this.label8.Size = new System.Drawing.Size(70, 12);
            this.label8.TabIndex = 27;
            this.label8.Text = "Max Speed";
            this.label8.TextAlign = System.Drawing.ContentAlignment.MiddleLeft;
            // 
            // label9
            // 
            this.label9.AutoSize = true;
            this.label9.Location = new System.Drawing.Point(263, 141);
            this.label9.Name = "label9";
            this.label9.Size = new System.Drawing.Size(70, 12);
            this.label9.TabIndex = 26;
            this.label9.Text = "Start Speed";
            this.label9.TextAlign = System.Drawing.ContentAlignment.MiddleLeft;
            // 
            // tbxCCWDecelTime
            // 
            this.tbxCCWDecelTime.Location = new System.Drawing.Point(729, 138);
            this.tbxCCWDecelTime.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.tbxCCWDecelTime.Name = "tbxCCWDecelTime";
            this.tbxCCWDecelTime.Size = new System.Drawing.Size(53, 21);
            this.tbxCCWDecelTime.TabIndex = 25;
            this.tbxCCWDecelTime.Text = "100";
            // 
            // tbxCCWAccelTime
            // 
            this.tbxCCWAccelTime.Location = new System.Drawing.Point(600, 138);
            this.tbxCCWAccelTime.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.tbxCCWAccelTime.Name = "tbxCCWAccelTime";
            this.tbxCCWAccelTime.Size = new System.Drawing.Size(53, 21);
            this.tbxCCWAccelTime.TabIndex = 24;
            this.tbxCCWAccelTime.Text = "100";
            // 
            // tbxCCWMaxSpeed
            // 
            this.tbxCCWMaxSpeed.Location = new System.Drawing.Point(469, 138);
            this.tbxCCWMaxSpeed.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.tbxCCWMaxSpeed.Name = "tbxCCWMaxSpeed";
            this.tbxCCWMaxSpeed.Size = new System.Drawing.Size(53, 21);
            this.tbxCCWMaxSpeed.TabIndex = 23;
            this.tbxCCWMaxSpeed.Text = "1000";
            // 
            // tbxCCWStartSpeed
            // 
            this.tbxCCWStartSpeed.Location = new System.Drawing.Point(337, 138);
            this.tbxCCWStartSpeed.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.tbxCCWStartSpeed.Name = "tbxCCWStartSpeed";
            this.tbxCCWStartSpeed.Size = new System.Drawing.Size(53, 21);
            this.tbxCCWStartSpeed.TabIndex = 22;
            this.tbxCCWStartSpeed.Text = "100";
            // 
            // btnStopSlow
            // 
            this.btnStopSlow.BackColor = System.Drawing.SystemColors.Highlight;
            this.btnStopSlow.ForeColor = System.Drawing.Color.White;
            this.btnStopSlow.Location = new System.Drawing.Point(262, 80);
            this.btnStopSlow.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.btnStopSlow.Name = "btnStopSlow";
            this.btnStopSlow.Size = new System.Drawing.Size(260, 27);
            this.btnStopSlow.TabIndex = 30;
            this.btnStopSlow.Text = "Stop Slow";
            this.btnStopSlow.UseVisualStyleBackColor = false;
            this.btnStopSlow.Click += new System.EventHandler(this.btnStopSlow_Click);
            // 
            // label10
            // 
            this.label10.AutoSize = true;
            this.label10.Location = new System.Drawing.Point(661, 195);
            this.label10.Name = "label10";
            this.label10.Size = new System.Drawing.Size(70, 12);
            this.label10.TabIndex = 46;
            this.label10.Text = "Decel Time";
            this.label10.TextAlign = System.Drawing.ContentAlignment.MiddleLeft;
            // 
            // label11
            // 
            this.label11.AutoSize = true;
            this.label11.Location = new System.Drawing.Point(530, 195);
            this.label11.Name = "label11";
            this.label11.Size = new System.Drawing.Size(70, 12);
            this.label11.TabIndex = 45;
            this.label11.Text = "Accel Time";
            this.label11.TextAlign = System.Drawing.ContentAlignment.MiddleLeft;
            // 
            // label12
            // 
            this.label12.AutoSize = true;
            this.label12.Location = new System.Drawing.Point(398, 195);
            this.label12.Name = "label12";
            this.label12.Size = new System.Drawing.Size(70, 12);
            this.label12.TabIndex = 44;
            this.label12.Text = "Max Speed";
            this.label12.TextAlign = System.Drawing.ContentAlignment.MiddleLeft;
            // 
            // label13
            // 
            this.label13.AutoSize = true;
            this.label13.Location = new System.Drawing.Point(264, 195);
            this.label13.Name = "label13";
            this.label13.Size = new System.Drawing.Size(70, 12);
            this.label13.TabIndex = 43;
            this.label13.Text = "Start Speed";
            this.label13.TextAlign = System.Drawing.ContentAlignment.MiddleLeft;
            // 
            // tbxIncDecelTime
            // 
            this.tbxIncDecelTime.Location = new System.Drawing.Point(729, 192);
            this.tbxIncDecelTime.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.tbxIncDecelTime.Name = "tbxIncDecelTime";
            this.tbxIncDecelTime.Size = new System.Drawing.Size(53, 21);
            this.tbxIncDecelTime.TabIndex = 42;
            this.tbxIncDecelTime.Text = "100";
            // 
            // tbxIncAccelTime
            // 
            this.tbxIncAccelTime.Location = new System.Drawing.Point(600, 192);
            this.tbxIncAccelTime.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.tbxIncAccelTime.Name = "tbxIncAccelTime";
            this.tbxIncAccelTime.Size = new System.Drawing.Size(53, 21);
            this.tbxIncAccelTime.TabIndex = 41;
            this.tbxIncAccelTime.Text = "100";
            // 
            // tbxIncMaxSpeed
            // 
            this.tbxIncMaxSpeed.Location = new System.Drawing.Point(469, 192);
            this.tbxIncMaxSpeed.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.tbxIncMaxSpeed.Name = "tbxIncMaxSpeed";
            this.tbxIncMaxSpeed.Size = new System.Drawing.Size(53, 21);
            this.tbxIncMaxSpeed.TabIndex = 40;
            this.tbxIncMaxSpeed.Text = "1000";
            // 
            // tbxIncStartSpeed
            // 
            this.tbxIncStartSpeed.Location = new System.Drawing.Point(337, 192);
            this.tbxIncStartSpeed.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.tbxIncStartSpeed.Name = "tbxIncStartSpeed";
            this.tbxIncStartSpeed.Size = new System.Drawing.Size(53, 21);
            this.tbxIncStartSpeed.TabIndex = 39;
            this.tbxIncStartSpeed.Text = "100";
            // 
            // label14
            // 
            this.label14.AutoSize = true;
            this.label14.Location = new System.Drawing.Point(660, 172);
            this.label14.Name = "label14";
            this.label14.Size = new System.Drawing.Size(70, 12);
            this.label14.TabIndex = 38;
            this.label14.Text = "Decel Time";
            this.label14.TextAlign = System.Drawing.ContentAlignment.MiddleLeft;
            // 
            // label15
            // 
            this.label15.AutoSize = true;
            this.label15.Location = new System.Drawing.Point(529, 172);
            this.label15.Name = "label15";
            this.label15.Size = new System.Drawing.Size(70, 12);
            this.label15.TabIndex = 37;
            this.label15.Text = "Accel Time";
            this.label15.TextAlign = System.Drawing.ContentAlignment.MiddleLeft;
            // 
            // label16
            // 
            this.label16.AutoSize = true;
            this.label16.Location = new System.Drawing.Point(397, 172);
            this.label16.Name = "label16";
            this.label16.Size = new System.Drawing.Size(70, 12);
            this.label16.TabIndex = 36;
            this.label16.Text = "Max Speed";
            this.label16.TextAlign = System.Drawing.ContentAlignment.MiddleLeft;
            // 
            // label17
            // 
            this.label17.AutoSize = true;
            this.label17.Location = new System.Drawing.Point(263, 172);
            this.label17.Name = "label17";
            this.label17.Size = new System.Drawing.Size(70, 12);
            this.label17.TabIndex = 35;
            this.label17.Text = "Start Speed";
            this.label17.TextAlign = System.Drawing.ContentAlignment.MiddleLeft;
            // 
            // tbxAbsDecelTime
            // 
            this.tbxAbsDecelTime.Location = new System.Drawing.Point(729, 169);
            this.tbxAbsDecelTime.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.tbxAbsDecelTime.Name = "tbxAbsDecelTime";
            this.tbxAbsDecelTime.Size = new System.Drawing.Size(53, 21);
            this.tbxAbsDecelTime.TabIndex = 34;
            this.tbxAbsDecelTime.Text = "100";
            // 
            // tbxAbsAccelTime
            // 
            this.tbxAbsAccelTime.Location = new System.Drawing.Point(600, 169);
            this.tbxAbsAccelTime.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.tbxAbsAccelTime.Name = "tbxAbsAccelTime";
            this.tbxAbsAccelTime.Size = new System.Drawing.Size(53, 21);
            this.tbxAbsAccelTime.TabIndex = 33;
            this.tbxAbsAccelTime.Text = "100";
            // 
            // tbxAbsMaxSpeed
            // 
            this.tbxAbsMaxSpeed.Location = new System.Drawing.Point(469, 169);
            this.tbxAbsMaxSpeed.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.tbxAbsMaxSpeed.Name = "tbxAbsMaxSpeed";
            this.tbxAbsMaxSpeed.Size = new System.Drawing.Size(53, 21);
            this.tbxAbsMaxSpeed.TabIndex = 32;
            this.tbxAbsMaxSpeed.Text = "1000";
            // 
            // tbxAbsStartSpeed
            // 
            this.tbxAbsStartSpeed.Location = new System.Drawing.Point(337, 169);
            this.tbxAbsStartSpeed.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.tbxAbsStartSpeed.Name = "tbxAbsStartSpeed";
            this.tbxAbsStartSpeed.Size = new System.Drawing.Size(53, 21);
            this.tbxAbsStartSpeed.TabIndex = 31;
            this.tbxAbsStartSpeed.Text = "100";
            // 
            // label18
            // 
            this.label18.AutoSize = true;
            this.label18.Location = new System.Drawing.Point(794, 195);
            this.label18.Name = "label18";
            this.label18.Size = new System.Drawing.Size(27, 12);
            this.label18.TabIndex = 50;
            this.label18.Text = "Pos";
            this.label18.TextAlign = System.Drawing.ContentAlignment.MiddleLeft;
            // 
            // tbxIncPos
            // 
            this.tbxIncPos.Location = new System.Drawing.Point(825, 192);
            this.tbxIncPos.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.tbxIncPos.Name = "tbxIncPos";
            this.tbxIncPos.Size = new System.Drawing.Size(53, 21);
            this.tbxIncPos.TabIndex = 49;
            this.tbxIncPos.Text = "10000";
            // 
            // label19
            // 
            this.label19.AutoSize = true;
            this.label19.Location = new System.Drawing.Point(793, 171);
            this.label19.Name = "label19";
            this.label19.Size = new System.Drawing.Size(27, 12);
            this.label19.TabIndex = 48;
            this.label19.Text = "Pos";
            this.label19.TextAlign = System.Drawing.ContentAlignment.MiddleLeft;
            // 
            // tbxAbsPos
            // 
            this.tbxAbsPos.Location = new System.Drawing.Point(825, 169);
            this.tbxAbsPos.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.tbxAbsPos.Name = "tbxAbsPos";
            this.tbxAbsPos.Size = new System.Drawing.Size(53, 21);
            this.tbxAbsPos.TabIndex = 47;
            this.tbxAbsPos.Text = "100";
            // 
            // label20
            // 
            this.label20.AutoSize = true;
            this.label20.Location = new System.Drawing.Point(529, 88);
            this.label20.Name = "label20";
            this.label20.Size = new System.Drawing.Size(62, 12);
            this.label20.TabIndex = 52;
            this.label20.Text = "Logic Pos";
            this.label20.TextAlign = System.Drawing.ContentAlignment.MiddleLeft;
            // 
            // tbxLogicPos
            // 
            this.tbxLogicPos.Location = new System.Drawing.Point(600, 85);
            this.tbxLogicPos.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.tbxLogicPos.Name = "tbxLogicPos";
            this.tbxLogicPos.ReadOnly = true;
            this.tbxLogicPos.Size = new System.Drawing.Size(110, 21);
            this.tbxLogicPos.TabIndex = 51;
            this.tbxLogicPos.Text = "100";
            this.tbxLogicPos.TextAlign = System.Windows.Forms.HorizontalAlignment.Center;
            // 
            // label21
            // 
            this.label21.AutoSize = true;
            this.label21.Location = new System.Drawing.Point(726, 88);
            this.label21.Name = "label21";
            this.label21.Size = new System.Drawing.Size(56, 12);
            this.label21.TabIndex = 54;
            this.label21.Text = "Real Pos";
            this.label21.TextAlign = System.Drawing.ContentAlignment.MiddleLeft;
            // 
            // tbxRealPos
            // 
            this.tbxRealPos.Location = new System.Drawing.Point(794, 85);
            this.tbxRealPos.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.tbxRealPos.Name = "tbxRealPos";
            this.tbxRealPos.ReadOnly = true;
            this.tbxRealPos.Size = new System.Drawing.Size(110, 21);
            this.tbxRealPos.TabIndex = 53;
            this.tbxRealPos.Text = "100";
            this.tbxRealPos.TextAlign = System.Windows.Forms.HorizontalAlignment.Center;
            // 
            // label22
            // 
            this.label22.AutoSize = true;
            this.label22.Location = new System.Drawing.Point(267, 258);
            this.label22.Name = "label22";
            this.label22.Size = new System.Drawing.Size(54, 12);
            this.label22.TabIndex = 56;
            this.label22.Text = "Pin Input";
            this.label22.TextAlign = System.Drawing.ContentAlignment.MiddleLeft;
            // 
            // tbxPinInput
            // 
            this.tbxPinInput.Location = new System.Drawing.Point(328, 255);
            this.tbxPinInput.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.tbxPinInput.Name = "tbxPinInput";
            this.tbxPinInput.ReadOnly = true;
            this.tbxPinInput.Size = new System.Drawing.Size(53, 21);
            this.tbxPinInput.TabIndex = 55;
            this.tbxPinInput.Text = "100";
            // 
            // label23
            // 
            this.label23.AutoSize = true;
            this.label23.Location = new System.Drawing.Point(395, 258);
            this.label23.Name = "label23";
            this.label23.Size = new System.Drawing.Size(80, 12);
            this.label23.TabIndex = 58;
            this.label23.Text = "Digital Input 1";
            this.label23.TextAlign = System.Drawing.ContentAlignment.MiddleLeft;
            // 
            // tbxDI1
            // 
            this.tbxDI1.Location = new System.Drawing.Point(486, 255);
            this.tbxDI1.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.tbxDI1.Name = "tbxDI1";
            this.tbxDI1.ReadOnly = true;
            this.tbxDI1.Size = new System.Drawing.Size(53, 21);
            this.tbxDI1.TabIndex = 57;
            this.tbxDI1.Text = "100";
            // 
            // label24
            // 
            this.label24.AutoSize = true;
            this.label24.Location = new System.Drawing.Point(563, 258);
            this.label24.Name = "label24";
            this.label24.Size = new System.Drawing.Size(80, 12);
            this.label24.TabIndex = 60;
            this.label24.Text = "Digital Input 2";
            this.label24.TextAlign = System.Drawing.ContentAlignment.MiddleLeft;
            // 
            // tbxDI2
            // 
            this.tbxDI2.Location = new System.Drawing.Point(651, 255);
            this.tbxDI2.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.tbxDI2.Name = "tbxDI2";
            this.tbxDI2.ReadOnly = true;
            this.tbxDI2.Size = new System.Drawing.Size(53, 21);
            this.tbxDI2.TabIndex = 59;
            this.tbxDI2.Text = "100";
            // 
            // label25
            // 
            this.label25.AutoSize = true;
            this.label25.Location = new System.Drawing.Point(716, 257);
            this.label25.Name = "label25";
            this.label25.Size = new System.Drawing.Size(80, 12);
            this.label25.TabIndex = 62;
            this.label25.Text = "Digital Input 3";
            this.label25.TextAlign = System.Drawing.ContentAlignment.MiddleLeft;
            // 
            // tbxDI3
            // 
            this.tbxDI3.Location = new System.Drawing.Point(804, 254);
            this.tbxDI3.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.tbxDI3.Name = "tbxDI3";
            this.tbxDI3.ReadOnly = true;
            this.tbxDI3.Size = new System.Drawing.Size(53, 21);
            this.tbxDI3.TabIndex = 61;
            this.tbxDI3.Text = "100";
            // 
            // btnEmgStop
            // 
            this.btnEmgStop.BackColor = System.Drawing.Color.Red;
            this.btnEmgStop.ForeColor = System.Drawing.Color.White;
            this.btnEmgStop.Location = new System.Drawing.Point(263, 52);
            this.btnEmgStop.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.btnEmgStop.Name = "btnEmgStop";
            this.btnEmgStop.Size = new System.Drawing.Size(260, 27);
            this.btnEmgStop.TabIndex = 64;
            this.btnEmgStop.Text = "Emergency Stop";
            this.btnEmgStop.UseVisualStyleBackColor = false;
            this.btnEmgStop.Click += new System.EventHandler(this.btnEmgStop_Click);
            // 
            // btnCCWJog
            // 
            this.btnCCWJog.Location = new System.Drawing.Point(795, 137);
            this.btnCCWJog.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.btnCCWJog.Name = "btnCCWJog";
            this.btnCCWJog.Size = new System.Drawing.Size(111, 18);
            this.btnCCWJog.TabIndex = 66;
            this.btnCCWJog.Text = "CCW Jog";
            this.btnCCWJog.UseVisualStyleBackColor = true;
            this.btnCCWJog.MouseDown += new System.Windows.Forms.MouseEventHandler(this.btnCCWJog_MouseDown);
            this.btnCCWJog.MouseUp += new System.Windows.Forms.MouseEventHandler(this.btnCCWJog_MouseUp);
            // 
            // btnCWJog
            // 
            this.btnCWJog.Location = new System.Drawing.Point(795, 114);
            this.btnCWJog.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.btnCWJog.Name = "btnCWJog";
            this.btnCWJog.Size = new System.Drawing.Size(111, 18);
            this.btnCWJog.TabIndex = 65;
            this.btnCWJog.Text = "CW Jog";
            this.btnCWJog.UseVisualStyleBackColor = true;
            this.btnCWJog.MouseDown += new System.Windows.Forms.MouseEventHandler(this.btnCWJog_MouseDown);
            this.btnCWJog.MouseUp += new System.Windows.Forms.MouseEventHandler(this.btnCWJog_MouseUp);
            // 
            // textBox1
            // 
            this.textBox1.Location = new System.Drawing.Point(263, 365);
            this.textBox1.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.textBox1.Name = "textBox1";
            this.textBox1.ReadOnly = true;
            this.textBox1.Size = new System.Drawing.Size(200, 21);
            this.textBox1.TabIndex = 67;
            this.textBox1.Text = "Operation Control Group";
            // 
            // textBox2
            // 
            this.textBox2.Location = new System.Drawing.Point(469, 365);
            this.textBox2.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.textBox2.Name = "textBox2";
            this.textBox2.ReadOnly = true;
            this.textBox2.Size = new System.Drawing.Size(215, 21);
            this.textBox2.TabIndex = 68;
            this.textBox2.Text = "Max Speed";
            // 
            // textBox3
            // 
            this.textBox3.Location = new System.Drawing.Point(469, 391);
            this.textBox3.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.textBox3.Name = "textBox3";
            this.textBox3.ReadOnly = true;
            this.textBox3.Size = new System.Drawing.Size(215, 21);
            this.textBox3.TabIndex = 70;
            this.textBox3.Text = "Max Speed";
            // 
            // textBox4
            // 
            this.textBox4.Location = new System.Drawing.Point(263, 391);
            this.textBox4.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.textBox4.Name = "textBox4";
            this.textBox4.ReadOnly = true;
            this.textBox4.Size = new System.Drawing.Size(200, 21);
            this.textBox4.TabIndex = 69;
            this.textBox4.Text = "Operation Control Group";
            // 
            // textBox5
            // 
            this.textBox5.Location = new System.Drawing.Point(690, 391);
            this.textBox5.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.textBox5.Name = "textBox5";
            this.textBox5.ReadOnly = true;
            this.textBox5.Size = new System.Drawing.Size(79, 21);
            this.textBox5.TabIndex = 71;
            this.textBox5.Text = "100";
            // 
            // textBox6
            // 
            this.textBox6.Location = new System.Drawing.Point(508, 229);
            this.textBox6.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.textBox6.Name = "textBox6";
            this.textBox6.Size = new System.Drawing.Size(53, 21);
            this.textBox6.TabIndex = 72;
            this.textBox6.Text = "0";
            this.textBox6.Visible = false;
            // 
            // textBox7
            // 
            this.textBox7.Location = new System.Drawing.Point(267, 337);
            this.textBox7.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.textBox7.Name = "textBox7";
            this.textBox7.Size = new System.Drawing.Size(53, 21);
            this.textBox7.TabIndex = 73;
            this.textBox7.Text = "0";
            this.textBox7.Visible = false;
            // 
            // cbxHomeSearch
            // 
            this.cbxHomeSearch.DropDownStyle = System.Windows.Forms.ComboBoxStyle.DropDownList;
            this.cbxHomeSearch.FormattingEnabled = true;
            this.cbxHomeSearch.Items.AddRange(new object[] {
            "0-Home Search",
            "1-Limit Home Search",
            "2-Zero Point Home Search",
            "3-Torque Home Search"});
            this.cbxHomeSearch.Location = new System.Drawing.Point(267, 229);
            this.cbxHomeSearch.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.cbxHomeSearch.Name = "cbxHomeSearch";
            this.cbxHomeSearch.Size = new System.Drawing.Size(167, 20);
            this.cbxHomeSearch.TabIndex = 74;
            // 
            // btnReset
            // 
            this.btnReset.Location = new System.Drawing.Point(530, 55);
            this.btnReset.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.btnReset.Name = "btnReset";
            this.btnReset.Size = new System.Drawing.Size(81, 24);
            this.btnReset.TabIndex = 75;
            this.btnReset.Text = "Reset";
            this.btnReset.UseVisualStyleBackColor = true;
            this.btnReset.Click += new System.EventHandler(this.btnReset_Click);
            // 
            // btnAlarmReset
            // 
            this.btnAlarmReset.Location = new System.Drawing.Point(617, 56);
            this.btnAlarmReset.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.btnAlarmReset.Name = "btnAlarmReset";
            this.btnAlarmReset.Size = new System.Drawing.Size(94, 24);
            this.btnAlarmReset.TabIndex = 76;
            this.btnAlarmReset.Text = "Alarm Reset";
            this.btnAlarmReset.UseVisualStyleBackColor = true;
            this.btnAlarmReset.Click += new System.EventHandler(this.btnAlarmReset_Click);
            // 
            // label27
            // 
            this.label27.AutoSize = true;
            this.label27.Location = new System.Drawing.Point(398, 287);
            this.label27.Name = "label27";
            this.label27.Size = new System.Drawing.Size(50, 12);
            this.label27.TabIndex = 81;
            this.label27.Text = "Warning";
            this.label27.TextAlign = System.Drawing.ContentAlignment.MiddleLeft;
            // 
            // txtWarning
            // 
            this.txtWarning.Location = new System.Drawing.Point(486, 283);
            this.txtWarning.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.txtWarning.Name = "txtWarning";
            this.txtWarning.ReadOnly = true;
            this.txtWarning.Size = new System.Drawing.Size(53, 21);
            this.txtWarning.TabIndex = 80;
            this.txtWarning.Text = "100";
            // 
            // label28
            // 
            this.label28.AutoSize = true;
            this.label28.Location = new System.Drawing.Point(267, 287);
            this.label28.Name = "label28";
            this.label28.Size = new System.Drawing.Size(38, 12);
            this.label28.TabIndex = 79;
            this.label28.Text = "Alarm";
            this.label28.TextAlign = System.Drawing.ContentAlignment.MiddleLeft;
            // 
            // txtAlarmStatus
            // 
            this.txtAlarmStatus.Location = new System.Drawing.Point(328, 283);
            this.txtAlarmStatus.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.txtAlarmStatus.Name = "txtAlarmStatus";
            this.txtAlarmStatus.ReadOnly = true;
            this.txtAlarmStatus.Size = new System.Drawing.Size(53, 21);
            this.txtAlarmStatus.TabIndex = 78;
            this.txtAlarmStatus.Text = "100";
            // 
            // btnStatus
            // 
            this.btnStatus.Location = new System.Drawing.Point(143, 281);
            this.btnStatus.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.btnStatus.Name = "btnStatus";
            this.btnStatus.Size = new System.Drawing.Size(108, 23);
            this.btnStatus.TabIndex = 77;
            this.btnStatus.Text = "Alarm Status";
            this.btnStatus.UseVisualStyleBackColor = true;
            this.btnStatus.Click += new System.EventHandler(this.btnStatus_Click);
            // 
            // tbxInPosition
            // 
            this.tbxInPosition.Location = new System.Drawing.Point(804, 287);
            this.tbxInPosition.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.tbxInPosition.Name = "tbxInPosition";
            this.tbxInPosition.ReadOnly = true;
            this.tbxInPosition.Size = new System.Drawing.Size(53, 21);
            this.tbxInPosition.TabIndex = 82;
            this.tbxInPosition.Text = "100";
            // 
            // btnClearPos
            // 
            this.btnClearPos.Location = new System.Drawing.Point(717, 56);
            this.btnClearPos.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.btnClearPos.Name = "btnClearPos";
            this.btnClearPos.Size = new System.Drawing.Size(105, 24);
            this.btnClearPos.TabIndex = 83;
            this.btnClearPos.Text = "Clear Position";
            this.btnClearPos.UseVisualStyleBackColor = true;
            this.btnClearPos.Click += new System.EventHandler(this.btnClearPos_Click);
            // 
            // label29
            // 
            this.label29.AutoSize = true;
            this.label29.Location = new System.Drawing.Point(736, 291);
            this.label29.Name = "label29";
            this.label29.Size = new System.Drawing.Size(37, 12);
            this.label29.TabIndex = 84;
            this.label29.Text = "InPos";
            this.label29.TextAlign = System.Drawing.ContentAlignment.MiddleLeft;
            // 
            // txtRunningMode
            // 
            this.txtRunningMode.Location = new System.Drawing.Point(269, 311);
            this.txtRunningMode.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.txtRunningMode.Name = "txtRunningMode";
            this.txtRunningMode.ReadOnly = true;
            this.txtRunningMode.Size = new System.Drawing.Size(63, 21);
            this.txtRunningMode.TabIndex = 86;
            // 
            // timerInPosition
            // 
            this.timerInPosition.Tick += new System.EventHandler(this.timerInPosition_Tick);
            // 
            // cbxRunningMode
            // 
            this.cbxRunningMode.DropDownStyle = System.Windows.Forms.ComboBoxStyle.DropDownList;
            this.cbxRunningMode.Enabled = false;
            this.cbxRunningMode.FormattingEnabled = true;
            this.cbxRunningMode.Items.AddRange(new object[] {
            "0-Ready",
            "1-Continue",
            "2-Jog",
            "3-Index",
            "4-Home Search",
            "5-Program",
            "6-Incremental",
            "7-Absolute",
            "8-Remote Continue",
            "9-Remote Index"});
            this.cbxRunningMode.Location = new System.Drawing.Point(338, 312);
            this.cbxRunningMode.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.cbxRunningMode.Name = "cbxRunningMode";
            this.cbxRunningMode.Size = new System.Drawing.Size(167, 20);
            this.cbxRunningMode.TabIndex = 87;
            // 
            // listViewDeviceModels
            // 
            this.listViewDeviceModels.HideSelection = false;
            this.listViewDeviceModels.Location = new System.Drawing.Point(5, 55);
            this.listViewDeviceModels.Name = "listViewDeviceModels";
            this.listViewDeviceModels.Size = new System.Drawing.Size(129, 315);
            this.listViewDeviceModels.TabIndex = 88;
            this.listViewDeviceModels.UseCompatibleStateImageBehavior = false;
            // 
            // lblStatus
            // 
            this.lblStatus.Anchor = ((System.Windows.Forms.AnchorStyles)(((System.Windows.Forms.AnchorStyles.Top | System.Windows.Forms.AnchorStyles.Bottom) 
            | System.Windows.Forms.AnchorStyles.Left)));
            this.lblStatus.AutoSize = true;
            this.lblStatus.Location = new System.Drawing.Point(7, 377);
            this.lblStatus.Name = "lblStatus";
            this.lblStatus.Size = new System.Drawing.Size(0, 12);
            this.lblStatus.TabIndex = 89;
            this.lblStatus.TextAlign = System.Drawing.ContentAlignment.MiddleLeft;
            // 
            // progressBar
            // 
            this.progressBar.Location = new System.Drawing.Point(5, 371);
            this.progressBar.Name = "progressBar";
            this.progressBar.Size = new System.Drawing.Size(127, 18);
            this.progressBar.TabIndex = 90;
            // 
            // label31
            // 
            this.label31.AutoSize = true;
            this.label31.Location = new System.Drawing.Point(563, 291);
            this.label31.Name = "label31";
            this.label31.Size = new System.Drawing.Size(78, 12);
            this.label31.TabIndex = 92;
            this.label31.Text = "Servo On/Off";
            this.label31.TextAlign = System.Drawing.ContentAlignment.MiddleLeft;
            // 
            // tbxServoOnOff
            // 
            this.tbxServoOnOff.Location = new System.Drawing.Point(651, 287);
            this.tbxServoOnOff.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.tbxServoOnOff.Name = "tbxServoOnOff";
            this.tbxServoOnOff.ReadOnly = true;
            this.tbxServoOnOff.Size = new System.Drawing.Size(53, 21);
            this.tbxServoOnOff.TabIndex = 91;
            this.tbxServoOnOff.Text = "100";
            // 
            // btnRunningMode
            // 
            this.btnRunningMode.Enabled = false;
            this.btnRunningMode.Location = new System.Drawing.Point(143, 309);
            this.btnRunningMode.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.btnRunningMode.Name = "btnRunningMode";
            this.btnRunningMode.Size = new System.Drawing.Size(108, 23);
            this.btnRunningMode.TabIndex = 85;
            this.btnRunningMode.Text = "Running Mode";
            this.btnRunningMode.UseVisualStyleBackColor = true;
            // 
            // FormMain
            // 
            this.AutoScaleDimensions = new System.Drawing.SizeF(7F, 12F);
            this.AutoScaleMode = System.Windows.Forms.AutoScaleMode.Font;
            this.ClientSize = new System.Drawing.Size(914, 530);
            this.Controls.Add(this.label31);
            this.Controls.Add(this.tbxServoOnOff);
            this.Controls.Add(this.progressBar);
            this.Controls.Add(this.lblStatus);
            this.Controls.Add(this.listViewDeviceModels);
            this.Controls.Add(this.cbxRunningMode);
            this.Controls.Add(this.txtRunningMode);
            this.Controls.Add(this.btnRunningMode);
            this.Controls.Add(this.label29);
            this.Controls.Add(this.btnClearPos);
            this.Controls.Add(this.tbxInPosition);
            this.Controls.Add(this.label27);
            this.Controls.Add(this.txtWarning);
            this.Controls.Add(this.label28);
            this.Controls.Add(this.txtAlarmStatus);
            this.Controls.Add(this.btnStatus);
            this.Controls.Add(this.btnAlarmReset);
            this.Controls.Add(this.btnReset);
            this.Controls.Add(this.cbxHomeSearch);
            this.Controls.Add(this.textBox7);
            this.Controls.Add(this.textBox6);
            this.Controls.Add(this.textBox5);
            this.Controls.Add(this.textBox3);
            this.Controls.Add(this.textBox4);
            this.Controls.Add(this.textBox2);
            this.Controls.Add(this.textBox1);
            this.Controls.Add(this.btnCCWJog);
            this.Controls.Add(this.btnCWJog);
            this.Controls.Add(this.btnEmgStop);
            this.Controls.Add(this.label25);
            this.Controls.Add(this.tbxDI3);
            this.Controls.Add(this.label24);
            this.Controls.Add(this.tbxDI2);
            this.Controls.Add(this.label23);
            this.Controls.Add(this.tbxDI1);
            this.Controls.Add(this.label22);
            this.Controls.Add(this.tbxPinInput);
            this.Controls.Add(this.label21);
            this.Controls.Add(this.tbxRealPos);
            this.Controls.Add(this.label20);
            this.Controls.Add(this.tbxLogicPos);
            this.Controls.Add(this.label18);
            this.Controls.Add(this.tbxIncPos);
            this.Controls.Add(this.label19);
            this.Controls.Add(this.tbxAbsPos);
            this.Controls.Add(this.label10);
            this.Controls.Add(this.label11);
            this.Controls.Add(this.label12);
            this.Controls.Add(this.label13);
            this.Controls.Add(this.tbxIncDecelTime);
            this.Controls.Add(this.tbxIncAccelTime);
            this.Controls.Add(this.tbxIncMaxSpeed);
            this.Controls.Add(this.tbxIncStartSpeed);
            this.Controls.Add(this.label14);
            this.Controls.Add(this.label15);
            this.Controls.Add(this.label16);
            this.Controls.Add(this.label17);
            this.Controls.Add(this.tbxAbsDecelTime);
            this.Controls.Add(this.tbxAbsAccelTime);
            this.Controls.Add(this.tbxAbsMaxSpeed);
            this.Controls.Add(this.tbxAbsStartSpeed);
            this.Controls.Add(this.btnStopSlow);
            this.Controls.Add(this.label6);
            this.Controls.Add(this.label7);
            this.Controls.Add(this.label8);
            this.Controls.Add(this.label9);
            this.Controls.Add(this.tbxCCWDecelTime);
            this.Controls.Add(this.tbxCCWAccelTime);
            this.Controls.Add(this.tbxCCWMaxSpeed);
            this.Controls.Add(this.tbxCCWStartSpeed);
            this.Controls.Add(this.label5);
            this.Controls.Add(this.label4);
            this.Controls.Add(this.label3);
            this.Controls.Add(this.label2);
            this.Controls.Add(this.tbxCWDecelTime);
            this.Controls.Add(this.tbxCWAccelTime);
            this.Controls.Add(this.tbxCWMaxSpeed);
            this.Controls.Add(this.tbxCWStartSpeed);
            this.Controls.Add(this.btnWriteParameter);
            this.Controls.Add(this.btnReadParameter);
            this.Controls.Add(this.btnProgramStep);
            this.Controls.Add(this.btnIO);
            this.Controls.Add(this.btnHome);
            this.Controls.Add(this.btnIncPos);
            this.Controls.Add(this.btnAbsPos);
            this.Controls.Add(this.btnCCW);
            this.Controls.Add(this.btnCW);
            this.Controls.Add(this.cbxServoEnabled);
            this.Controls.Add(this.btnGetDeviceInfo);
            this.Controls.Add(this.lbxMessage);
            this.Controls.Add(this.panel2);
            this.FormBorderStyle = System.Windows.Forms.FormBorderStyle.FixedDialog;
            this.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.MaximizeBox = false;
            this.Name = "FormMain";
            this.StartPosition = System.Windows.Forms.FormStartPosition.CenterScreen;
            this.Text = "ACSMotion Test";
            this.panel2.ResumeLayout(false);
            this.panel2.PerformLayout();
            this.contextMenuStrip1.ResumeLayout(false);
            this.ResumeLayout(false);
            this.PerformLayout();

        }

        #endregion
        private Panel panel2;
        private Label lbSDKVer;
        private ListBox lbxMessage;
        private Button btnSDKLoad;
        private Button btnDisconnect;
        private TextBox tbxIPAddr;
        private Label label1;
        private Button btnGetDeviceInfo;
        private CheckBox cbxServoEnabled;
        private Button btnCW;
        private Button btnCCW;
        private Button btnIncPos;
        private Button btnAbsPos;
        private System.Windows.Forms.Timer timerPos;
        private Button btnHome;
        private Button btnIO;
        private Button btnProgramStep;
        private Button btnReadParameter;
        private Button btnWriteParameter;
        private TextBox tbxPort;
        private TextBox tbxCWStartSpeed;
        private TextBox tbxCWMaxSpeed;
        private TextBox tbxCWDecelTime;
        private TextBox tbxCWAccelTime;
        private Label label2;
        private Label label3;
        private Label label4;
        private Label label5;
        private Label label6;
        private Label label7;
        private Label label8;
        private Label label9;
        private TextBox tbxCCWDecelTime;
        private TextBox tbxCCWAccelTime;
        private TextBox tbxCCWMaxSpeed;
        private TextBox tbxCCWStartSpeed;
        private Button btnStopSlow;
        private Label label10;
        private Label label11;
        private Label label12;
        private Label label13;
        private TextBox tbxIncDecelTime;
        private TextBox tbxIncAccelTime;
        private TextBox tbxIncMaxSpeed;
        private TextBox tbxIncStartSpeed;
        private Label label14;
        private Label label15;
        private Label label16;
        private Label label17;
        private TextBox tbxAbsDecelTime;
        private TextBox tbxAbsAccelTime;
        private TextBox tbxAbsMaxSpeed;
        private TextBox tbxAbsStartSpeed;
        private Label label18;
        private TextBox tbxIncPos;
        private Label label19;
        private TextBox tbxAbsPos;
        private Label label20;
        private TextBox tbxLogicPos;
        private Label label21;
        private TextBox tbxRealPos;
        private Label label22;
        private TextBox tbxPinInput;
        private Label label23;
        private TextBox tbxDI1;
        private Label label24;
        private TextBox tbxDI2;
        private Label label25;
        private TextBox tbxDI3;
        private Button btnEmgStop;
        private Button btnCCWJog;
        private Button btnCWJog;
        private TextBox textBox1;
        private TextBox textBox2;
        private TextBox textBox3;
        private TextBox textBox4;
        private TextBox textBox5;
        private ContextMenuStrip contextMenuStrip1;
        private ToolStripMenuItem copyToolStripMenuItem;
        private Label label26;
        private TextBox textBox6;
        private TextBox textBox7;
        private ComboBox cbxHomeSearch;
        private Button btnReset;
        private Button btnAlarmReset;
        private Label label27;
        private TextBox txtWarning;
        private Label label28;
        private TextBox txtAlarmStatus;
        private Button btnStatus;
        private TextBox tbxInPosition;
        private Button btnClearPos;
        private Label label29;
        private ToolStripMenuItem toolStripMenuItem1;
        private Button btnConnect;
        private TextBox txtRunningMode;
        private Timer timerInPosition;
        private Label lbTimer;
        private ComboBox cbxRunningMode;
        private TextBox tbxInterval;
        private Label label30;
        private Button btnSearch;
        private ListView listViewDeviceModels;
        private Label lblStatus;
        private ProgressBar progressBar;
        private Label label31;
        private TextBox tbxServoOnOff;
        private Button btnRunningMode;
    }
}