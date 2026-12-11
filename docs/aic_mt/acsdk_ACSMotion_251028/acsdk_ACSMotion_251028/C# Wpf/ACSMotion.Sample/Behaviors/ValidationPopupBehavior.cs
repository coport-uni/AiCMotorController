using System.Windows;
using System.Windows.Controls;

namespace ACSMotion.Sample.Behaviors
{
    /// <summary>
    /// Attached behavior that shows a MessageBox when a validation error occurs
    /// on a FrameworkElement (e.g., TextBox).
    ///
    /// Usage:
    ///   <TextBox
    ///       ... 
    ///       Validation.ErrorTemplate="{x:Null}"
    ///       local:ValidationPopupBehavior.ShowOnError="True" />
    ///
    /// Notes:
    /// - Subscribes to Validation.Error events when enabled.
    /// - Displays the ValidationError.ErrorContent (if string) in a warning MessageBox.
    /// - Only reacts when an error is ADDED (not when it is cleared).
    /// </summary>
    public static class ValidationPopupBehavior
    {
        /// <summary>
        /// Enables/disables the behavior that shows a popup (MessageBox) on validation error.
        /// </summary>
        public static readonly DependencyProperty ShowOnErrorProperty =
            DependencyProperty.RegisterAttached(
                "ShowOnError",
                typeof(bool),
                typeof(ValidationPopupBehavior),
                new PropertyMetadata(false, OnShowOnErrorChanged));

        public static bool GetShowOnError(DependencyObject obj) =>
            (bool)obj.GetValue(ShowOnErrorProperty);

        public static void SetShowOnError(DependencyObject obj, bool value) =>
            obj.SetValue(ShowOnErrorProperty, value);

        /// <summary>
        /// Attach/detach the validation error handler whenever the attached property changes.
        /// </summary>
        private static void OnShowOnErrorChanged(DependencyObject d, DependencyPropertyChangedEventArgs e)
        {
            var fe = d as FrameworkElement;
            if (fe == null) return;

            // Always remove the handler first to avoid duplicates.
            Validation.RemoveErrorHandler(fe, OnValidationError);

            // Reattach only if enabled.
            var enable = (e.NewValue is bool) && (bool)e.NewValue;
            if (enable)
                Validation.AddErrorHandler(fe, OnValidationError);
        }

        /// <summary>
        /// Shows a warning MessageBox with the error message when a validation error is added.
        /// </summary>
        private static void OnValidationError(object sender, ValidationErrorEventArgs e)
        {
            // Only handle when a new error is added; ignore when errors are removed.
            if (e.Action != ValidationErrorEventAction.Added) return;

            // Extract the error message (if provided as a string).
            var msg = e.Error != null ? e.Error.ErrorContent as string : null;
            if (!string.IsNullOrWhiteSpace(msg))
            {
                try { MessageBox.Show(msg, "Invalid Input", MessageBoxButton.OK, MessageBoxImage.Warning); }
                catch { /* Swallow exceptions from UI threading or shutdown races */ }
            }
        }
    }
}
