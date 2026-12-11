using System;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Data;
using System.Windows.Threading;

namespace ACSMotion.Sample.Behaviors
{
    /// <summary>
    /// Attached behavior for TextBox that automatically reverts the text to the last valid value
    /// when a validation error occurs.
    ///
    /// How it works:
    /// - Tracks the most recent "valid" Text (stored as LastValidText).
    /// - Updates LastValidText when the binding successfully updates the source (SourceUpdated).
    /// - When a ValidationError is added, restores Text to LastValidText (or refreshes from source if none).
    ///
    /// Notes:
    /// - For SourceUpdated to fire, set NotifyOnSourceUpdated="True" on the Text binding in XAML.
    /// - This behavior only attaches to TextBox.
    /// </summary>
    public static class RevertOnValidationErrorBehavior
    {
        /// <summary>
        /// Enables/disables the behavior on a TextBox.
        /// </summary>
        public static readonly DependencyProperty EnableProperty =
            DependencyProperty.RegisterAttached(
                "Enable",
                typeof(bool),
                typeof(RevertOnValidationErrorBehavior),
                new PropertyMetadata(false, OnEnableChanged));

        public static void SetEnable(DependencyObject d, bool v) => d.SetValue(EnableProperty, v);
        public static bool GetEnable(DependencyObject d) => (bool)d.GetValue(EnableProperty);

        /// <summary>
        /// Stores the last known valid text value. Internal use only.
        /// </summary>
        private static readonly DependencyProperty LastValidTextProperty =
            DependencyProperty.RegisterAttached(
                "LastValidText",
                typeof(string),
                typeof(RevertOnValidationErrorBehavior),
                new PropertyMetadata(null));

        /// <summary>
        /// Attach/detach event handlers when the Enable flag changes.
        /// </summary>
        private static void OnEnableChanged(DependencyObject d, DependencyPropertyChangedEventArgs e)
        {
            var tb = d as TextBox;
            if (tb == null) return;

            // Always detach first to avoid duplicate handlers.
            Validation.RemoveErrorHandler(tb, OnValidationError);
            Binding.RemoveSourceUpdatedHandler(tb, OnSourceUpdated);

            if (e.NewValue is bool b && b)
            {
                // Initialize with current text as the first valid value.
                SetLastValid(tb, tb.Text);

                // SourceUpdated requires NotifyOnSourceUpdated="True" on the binding.
                Binding.AddSourceUpdatedHandler(tb, OnSourceUpdated);
                Validation.AddErrorHandler(tb, OnValidationError);
            }
        }

        /// <summary>
        /// When the binding successfully updates the source, treat the current Text as valid.
        /// </summary>
        private static void OnSourceUpdated(object sender, DataTransferEventArgs e)
        {
            var tb = sender as TextBox;
            if (tb == null) return;
            SetLastValid(tb, tb.Text);
        }

        /// <summary>
        /// When a validation error is added, revert the Text to the last valid value.
        /// </summary>
        private static void OnValidationError(object sender, ValidationErrorEventArgs e)
        {
            // Only react when an error is added (ignore removal).
            if (e.Action != ValidationErrorEventAction.Added) return;

            var tb = sender as TextBox;
            if (tb == null) return;

            // Snapshot of the last valid text.
            var last = GetLastValid(tb);

            // Defer to background priority to avoid interfering with current validation pipeline/UI updates.
            tb.Dispatcher.BeginInvoke(DispatcherPriority.Background, new Action(() =>
            {
                if (!string.IsNullOrEmpty(last))
                {
                    // Revert directly to the last valid text.
                    tb.Text = last;
                }
                else
                {
                    // If no last valid text stored, refresh from the binding source.
                    tb.GetBindingExpression(TextBox.TextProperty)?.UpdateTarget();
                }

                // Place the caret at the end for a smoother UX.
                tb.CaretIndex = tb.Text.Length;
            }));
        }

        /// <summary>
        /// Helper to store the last valid text.
        /// </summary>
        private static void SetLastValid(TextBox tb, string text) =>
            tb.SetValue(LastValidTextProperty, text);

        /// <summary>
        /// Helper to retrieve the last valid text.
        /// </summary>
        private static string GetLastValid(TextBox tb) =>
            (string)tb.GetValue(LastValidTextProperty);
    }
}
