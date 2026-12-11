using GalaSoft.MvvmLight;
using GalaSoft.MvvmLight.CommandWpf;
using GalaSoft.MvvmLight.Messaging;
using ACSMotion.Sample.Common;
using ACSMotion.Sample.Enums;
using System.ComponentModel;
using System.Runtime.CompilerServices;
using System.Windows;
using System.Threading.Tasks;
using System.Windows.Threading;
using System;

namespace ACSMotion.Sample.ViewModel
{
    public class ProgressBarViewModel : ViewModelBase, INotifyPropertyChanged
    {
        private int _progress;
        private bool _isIndeterminate;
        private DispatcherTimer _progressTimer;

        public int Progress { get => _progress; set { _progress = value; OnPropertyChanged(); } }
        public bool IsIndeterminate { get => _isIndeterminate; set { _isIndeterminate = value; OnPropertyChanged(); } }

        public RelayCommand<Window> OKProgressCommand { get; }
        public RelayCommand ResetProgressCommand { get; }

        public ProgressBarViewModel()
        {
            _progressTimer = new DispatcherTimer { Interval = TimeSpan.FromMilliseconds(50) };
            _progressTimer.Tick += (s, e) =>
            {
                if (Progress >= 100) { _progressTimer.Stop(); IsIndeterminate = false; return; }
                if (Progress < 90) Progress += 10; else Progress = 100;
            };

            OKProgressCommand = new RelayCommand<Window>(w => w?.Close());
        }

        private void OnReceiveSDKMessage(SDKMessage message)
        {
            if (message.Mode == SDKAPIMode.Search)
            {
                // When a search event is received, treat it as completed
                Progress = 100;
            }
        }

        public void Restart()
        {
            _progressTimer.Stop();
            Progress = 0;
            IsIndeterminate = true;
            _progressTimer.Start();
        }

        // (Can be removed if unused)
        private async Task StartProgress()
        {
            IsIndeterminate = true;
            await Task.Run(() =>
            {
                for (int i = 0; i <= 90; i++)
                {
                    Task.Delay(50).Wait();
                    if (Progress == 100) break;
                    Progress += 10;
                }
                Progress = 100;
            });
            IsIndeterminate = false;
        }

        public event PropertyChangedEventHandler PropertyChanged;
        protected virtual void OnPropertyChanged([CallerMemberName] string propertyName = null)
            => PropertyChanged?.Invoke(this, new PropertyChangedEventArgs(propertyName));
    }
}
