using System;
using System.Linq;
using System.Reflection;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Controls.Primitives;
using System.Windows.Data;
using System.Windows.Input;
using System.Windows.Media;

namespace ACSMotion.Sample.Behaviors
{
    /// <summary>
    /// - Bind MouseDown/MouseUp to ICommand
    /// - (Optional) Validate a group before executing the command
    /// - On validation failure: show a message, block execution, and restore the TextBox to the previous (source) value
    /// - Guard normal Button(Command) clicks in the preview phase (block Click)
    /// </summary>
    public static class ButtonMouseBehavior
    {
        // ====== Common settings ======

        /// <summary>
        /// If true, perform validation (by updating bound sources to trigger ValidationRules)
        /// for the specified ValidationGroup before executing the command.
        /// If any error exists, block execution.
        /// </summary>
        public static readonly DependencyProperty ValidateBeforeExecuteProperty =
            DependencyProperty.RegisterAttached(
                "ValidateBeforeExecute",
                typeof(bool),
                typeof(ButtonMouseBehavior),
                new PropertyMetadata(false, OnValidateBeforeExecuteChanged));

        public static void SetValidateBeforeExecute(DependencyObject obj, bool value) =>
            obj.SetValue(ValidateBeforeExecuteProperty, value);

        public static bool GetValidateBeforeExecute(DependencyObject obj) =>
            (bool)obj.GetValue(ValidateBeforeExecuteProperty);

        /// <summary>
        /// A logical validation group name. TextBoxes with the same group name are validated together.
        /// If null/empty, all TextBoxes with a Text binding that has ValidationRules are searched.
        /// </summary>
        public static readonly DependencyProperty ValidationGroupProperty =
            DependencyProperty.RegisterAttached(
                "ValidationGroup",
                typeof(string),
                typeof(ButtonMouseBehavior),
                new PropertyMetadata(null));

        public static void SetValidationGroup(DependencyObject obj, string value) =>
            obj.SetValue(ValidationGroupProperty, value);

        public static string GetValidationGroup(DependencyObject obj) =>
            (string)obj.GetValue(ValidationGroupProperty);

        // ====== Handler storage DPs used to guard normal Button(Command) in Preview phase ======
        // We store handlers in DPs so that we can detach them later.

        private static readonly DependencyProperty ClickGuardMouseDownHandlerProperty =
            DependencyProperty.RegisterAttached(
                "ClickGuardMouseDownHandler",
                typeof(MouseButtonEventHandler),
                typeof(ButtonMouseBehavior),
                new PropertyMetadata(null));

        private static readonly DependencyProperty ClickGuardKeyDownHandlerProperty =
            DependencyProperty.RegisterAttached(
                "ClickGuardKeyDownHandler",
                typeof(KeyEventHandler),
                typeof(ButtonMouseBehavior),
                new PropertyMetadata(null));

        /// <summary>
        /// When ValidateBeforeExecute is set on a ButtonBase, attach validation guards to
        /// PreviewMouseLeftButtonDown and PreviewKeyDown so that Click (including Enter/Space) is blocked
        /// if validation fails. Buttons that already use MouseDownCommand/MouseUpCommand are skipped
        /// to avoid double-guarding.
        /// </summary>
        private static void OnValidateBeforeExecuteChanged(DependencyObject d, DependencyPropertyChangedEventArgs e)
        {
            var element = d as UIElement;
            if (element == null) return;

            // Skip if this "jog" button uses mouse commands (already guarded)
            bool hasMouseDownCmd = GetMouseDownCommand(d) != null;
            bool hasMouseUpCmd = GetMouseUpCommand(d) != null;

            // Only attach preview guards to ButtonBase (Button/ToggleButton, etc.)
            if (d is ButtonBase btn && !hasMouseDownCmd && !hasMouseUpCmd)
            {
                // Detach if switched to false
                if (!(bool)e.NewValue)
                {
                    if (GetValue<MouseButtonEventHandler>(btn, ClickGuardMouseDownHandlerProperty) is MouseButtonEventHandler oldMD)
                    {
                        btn.PreviewMouseLeftButtonDown -= oldMD;
                        btn.ClearValue(ClickGuardMouseDownHandlerProperty);
                    }
                    if (GetValue<KeyEventHandler>(btn, ClickGuardKeyDownHandlerProperty) is KeyEventHandler oldKD)
                    {
                        btn.PreviewKeyDown -= oldKD;
                        btn.ClearValue(ClickGuardKeyDownHandlerProperty);
                    }
                    return;
                }

                // Attach guards when switched to true
                // Mouse click preview guard
                MouseButtonEventHandler md = (s, args) =>
                {
                    if (!GetValidateBeforeExecute(btn)) return;

                    string group = GetValidationGroup(btn);
                    if (!ValidateGroup(btn, group, out string err))
                    {
                        if (!string.IsNullOrEmpty(err))
                            MessageBox.Show(err, "Invalid Motion Parameters", MessageBoxButton.OK, MessageBoxImage.Warning);

                        args.Handled = true; // Block Click entirely
                    }
                };
                btn.SetValue(ClickGuardMouseDownHandlerProperty, md);
                btn.PreviewMouseLeftButtonDown += md;

                // Keyboard (Enter/Space) preview guard
                KeyEventHandler kd = (s, args) =>
                {
                    if (!GetValidateBeforeExecute(btn)) return;

                    if (args.Key == Key.Enter || args.Key == Key.Space)
                    {
                        string group = GetValidationGroup(btn);
                        if (!ValidateGroup(btn, group, out string err))
                        {
                            if (!string.IsNullOrEmpty(err))
                                MessageBox.Show(err, "Invalid Motion Parameters", MessageBoxButton.OK, MessageBoxImage.Warning);

                            args.Handled = true; // Block key-initiated Click
                        }
                    }
                };
                btn.SetValue(ClickGuardKeyDownHandlerProperty, kd);
                btn.PreviewKeyDown += kd;
            }
        }

        // ====== MouseDown command binding ======

        /// <summary>
        /// ICommand to execute at UIElement.PreviewMouseDown.
        /// MouseButtonEventArgs is passed as the CommandParameter.
        /// </summary>
        public static readonly DependencyProperty MouseDownCommandProperty =
            DependencyProperty.RegisterAttached(
                "MouseDownCommand",
                typeof(ICommand),
                typeof(ButtonMouseBehavior),
                new PropertyMetadata(null, OnMouseDownCommandChanged));

        public static void SetMouseDownCommand(DependencyObject obj, ICommand value) =>
            obj.SetValue(MouseDownCommandProperty, value);

        public static ICommand GetMouseDownCommand(DependencyObject obj) =>
            (ICommand)obj.GetValue(MouseDownCommandProperty);

        // Store handler reference so it can be removed later
        private static readonly DependencyProperty MouseDownHandlerProperty =
            DependencyProperty.RegisterAttached(
                "MouseDownHandler",
                typeof(MouseButtonEventHandler),
                typeof(ButtonMouseBehavior),
                new PropertyMetadata(null));

        private static void OnMouseDownCommandChanged(DependencyObject d, DependencyPropertyChangedEventArgs e)
        {
            var element = d as UIElement;
            if (element == null) return;

            // Remove previous handler to avoid duplicates
            if (GetValue<MouseButtonEventHandler>(element, MouseDownHandlerProperty) is MouseButtonEventHandler oldHandler)
            {
                element.PreviewMouseDown -= oldHandler;
                element.ClearValue(MouseDownHandlerProperty);
            }

            // Attach new handler
            if (e.NewValue is ICommand)
            {
                MouseButtonEventHandler handler = (sender, args) =>
                {
                    var cmd = GetMouseDownCommand(element);
                    if (cmd == null) return;

                    // Optional: validate group before execution
                    if (GetValidateBeforeExecute(element))
                    {
                        string group = GetValidationGroup(element);
                        if (!ValidateGroup(element, group, out string errMsg))
                        {
                            if (!string.IsNullOrEmpty(errMsg))
                                MessageBox.Show(errMsg, "Invalid Motion Parameters", MessageBoxButton.OK, MessageBoxImage.Warning);
                            args.Handled = true;   // Block execution
                            return;
                        }
                    }

                    // Pass MouseButtonEventArgs as parameter
                    if (cmd.CanExecute(args)) cmd.Execute(args);
                };

                element.SetValue(MouseDownHandlerProperty, handler);
                element.PreviewMouseDown += handler;
            }
        }

        // ====== MouseUp command binding ======

        /// <summary>
        /// ICommand to execute at UIElement.PreviewMouseUp.
        /// MouseButtonEventArgs is passed as the CommandParameter.
        /// </summary>
        public static readonly DependencyProperty MouseUpCommandProperty =
            DependencyProperty.RegisterAttached(
                "MouseUpCommand",
                typeof(ICommand),
                typeof(ButtonMouseBehavior),
                new PropertyMetadata(null, OnMouseUpCommandChanged));

        public static void SetMouseUpCommand(DependencyObject obj, ICommand value) =>
            obj.SetValue(MouseUpCommandProperty, value);

        public static ICommand GetMouseUpCommand(DependencyObject obj) =>
            (ICommand)obj.GetValue(MouseUpCommandProperty);

        private static readonly DependencyProperty MouseUpHandlerProperty =
            DependencyProperty.RegisterAttached(
                "MouseUpHandler",
                typeof(MouseButtonEventHandler),
                typeof(ButtonMouseBehavior),
                new PropertyMetadata(null));

        private static void OnMouseUpCommandChanged(DependencyObject d, DependencyPropertyChangedEventArgs e)
        {
            var element = d as UIElement;
            if (element == null) return;

            // Remove previous handler
            if (GetValue<MouseButtonEventHandler>(element, MouseUpHandlerProperty) is MouseButtonEventHandler oldHandler)
            {
                element.PreviewMouseUp -= oldHandler;
                element.ClearValue(MouseUpHandlerProperty);
            }

            // Attach new handler
            if (e.NewValue is ICommand)
            {
                MouseButtonEventHandler handler = (sender, args) =>
                {
                    var cmd = GetMouseUpCommand(element);
                    if (cmd == null) return;

                    // Optional: validate group before execution
                    if (GetValidateBeforeExecute(element))
                    {
                        string group = GetValidationGroup(element);
                        if (!ValidateGroup(element, group, out string errMsg))
                        {
                            if (!string.IsNullOrEmpty(errMsg))
                                MessageBox.Show(errMsg, "Invalid Motion Parameters", MessageBoxButton.OK, MessageBoxImage.Warning);
                            args.Handled = true;   // Block execution
                            return;
                        }
                    }

                    if (cmd.CanExecute(args)) cmd.Execute(args);
                };

                element.SetValue(MouseUpHandlerProperty, handler);
                element.PreviewMouseUp += handler;
            }
        }

        // ====== Group validation (no message here; caller shows it) ======
        /// <summary>
        /// Starting from the Window containing 'origin' (or 'origin' itself if no window),
        /// find TextBoxes to validate:
        /// - If 'group' is specified: only TextBoxes with that group name
        /// - If 'group' is empty: all TextBoxes that have a Text binding with ValidationRules
        /// For each target TextBox, call UpdateSource on the Text binding to trigger ValidationRules.
        /// On the first error, return its message via 'firstErrorMessage', restore the TextBox to the
        /// previous source value, focus it, and return false. If all pass, return true.
        /// </summary>
        private static bool ValidateGroup(DependencyObject origin, string group, out string firstErrorMessage)
        {
            firstErrorMessage = null;

            // Root: window containing origin, or origin itself
            var root = Window.GetWindow(origin) as DependencyObject ?? origin;

            // Collect targets
            var targets = FindVisualChildren<TextBox>(root)
                          .Where(tb =>
                          {
                              var g = GetValidationGroup(tb);
                              return string.IsNullOrEmpty(group) ? HasTextBinding(tb)
                                                                 : string.Equals(g, group, StringComparison.Ordinal);
                          })
                          .ToList();

            // If a specific group was requested but none found, fall back to all TextBoxes with ValidationRules
            if (targets.Count == 0 && !string.IsNullOrEmpty(group))
            {
                targets = FindVisualChildren<TextBox>(root)
                            .Where(HasTextBinding)
                            .ToList();
            }

            foreach (var tb in targets)
            {
                var be = BindingOperations.GetBindingExpression(tb, TextBox.TextProperty);
                if (be == null) continue;

                // Update source => triggers ValidationRules
                be.UpdateSource();

                // On failure: capture first error message, revert to source, and focus/select
                if (Validation.GetHasError(tb))
                {
                    var err = Validation.GetErrors(tb).FirstOrDefault();
                    firstErrorMessage = err != null && err.ErrorContent != null
                        ? err.ErrorContent.ToString()
                        : "Invalid value.";

                    // Restore TextBox.Text to the current source value
                    RevertTextBoxToSource(tb, be);

                    // UX nicety: focus and select all
                    try { tb.Focus(); tb.SelectAll(); } catch { }
                    return false;
                }
            }
            return true;
        }

        /// <summary>
        /// Returns true if the TextBox.Text has a Binding and that Binding contains at least one ValidationRule.
        /// </summary>
        private static bool HasTextBinding(TextBox tb)
        {
            var b = BindingOperations.GetBinding(tb, TextBox.TextProperty);
            return b != null && b.ValidationRules != null && b.ValidationRules.Count > 0;
        }

        /// <summary>
        /// Read the current source value from the BindingExpression, set TextBox.Text to that value,
        /// then call UpdateTarget to sync the binding. If reflection fails, still attempt UpdateTarget.
        /// </summary>
        private static void RevertTextBoxToSource(TextBox tb, BindingExpression be)
        {
            try
            {
                object source = be.ResolvedSource;                  // bound source object
                string prop = be.ResolvedSourcePropertyName;        // bound property name
                if (source != null && !string.IsNullOrEmpty(prop))
                {
                    var pi = source.GetType().GetProperty(prop, BindingFlags.Public | BindingFlags.Instance);
                    if (pi != null)
                    {
                        var val = pi.GetValue(source, null);
                        tb.Text = val != null ? val.ToString() : string.Empty;
                        be.UpdateTarget(); // sync binding/target
                        return;
                    }
                }
            }
            catch { /* ignore reflection failures */ }

            // Last resort: try syncing target
            try { be.UpdateTarget(); } catch { }
        }

        /// <summary>
        /// Type-safe helper to retrieve a DP value and cast it.
        /// </summary>
        private static T GetValue<T>(DependencyObject d, DependencyProperty dp) where T : class
            => d.GetValue(dp) as T;

        // ====== VisualTree helper ======
        /// <summary>
        /// Enumerate descendants of type T in the visual tree starting from depObj.
        /// </summary>
        private static System.Collections.Generic.IEnumerable<T> FindVisualChildren<T>(DependencyObject depObj) where T : DependencyObject
        {
            if (depObj == null) yield break;

            for (int i = 0, n = VisualTreeHelper.GetChildrenCount(depObj); i < n; i++)
            {
                var child = VisualTreeHelper.GetChild(depObj, i);
                if (child is T)
                    yield return (T)child;

                foreach (var c in FindVisualChildren<T>(child))
                    yield return c;
            }
        }
    }
}
