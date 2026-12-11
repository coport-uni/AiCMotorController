using ACSMotion.Sample.ViewModel;
using CommonServiceLocator;
using GalaSoft.MvvmLight.Ioc;
using ACSMotion.Sample.Service;

namespace ACSMotion.Sample.ViewModel
{
    /// <summary>
    /// Holds static registrations for all ViewModels in the application
    /// and exposes them for XAML bindings via the ServiceLocator.
    /// </summary>
    public class ViewModelLocator
    {
        /// <summary>
        /// Configures the IoC container and registers ViewModels (and services if needed).
        /// </summary>
        public ViewModelLocator()
        {
            // Set MVVM Light's SimpleIoc as the default ServiceLocator provider.
            ServiceLocator.SetLocatorProvider(() => SimpleIoc.Default);

            // Register ViewModels
            SimpleIoc.Default.Register<MainViewModel>();
            SimpleIoc.Default.Register<MotionControllerViewModel>();
            SimpleIoc.Default.Register<ProgressBarViewModel>();
        }

        /// <summary>
        /// Resolves the singleton instance of <see cref="MainViewModel"/>.
        /// </summary>
        public MainViewModel Main
        {
            get { return ServiceLocator.Current.GetInstance<MainViewModel>(); }
        }

        /// <summary>
        /// Resolves the singleton instance of <see cref="MotionControllerViewModel"/>.
        /// </summary>
        public MotionControllerViewModel MotionControllerViewModel
        {
            get { return ServiceLocator.Current.GetInstance<MotionControllerViewModel>(); }
        }

        /// <summary>
        /// Resolves the singleton instance of <see cref="ProgressBarViewModel"/>.
        /// </summary>
        public ProgressBarViewModel ProgressBarViewModel
        {
            get { return ServiceLocator.Current.GetInstance<ProgressBarViewModel>(); }
        }
    }
}