using System;
using System.Globalization;
using System.Windows.Controls;
using System.Windows.Data;

namespace ACSMotion.Sample.Converters
{
    /// <summary>
    /// Multi-value converter that returns a ListViewItem's 1-based index as a string.
    /// Intended for displaying row numbers alongside items in a ListView.
    ///
    /// Expected bindings (values array):
    ///   values[0] -> the ListViewItem (container)
    ///   values[1] -> the parent ListView
    ///
    /// Usage (example):
    ///   <TextBlock>
    ///     <TextBlock.Text>
    ///       <MultiBinding Converter="{StaticResource IndexConverter}">
    ///         <Binding RelativeSource="{RelativeSource AncestorType=ListViewItem}" />
    ///         <Binding RelativeSource="{RelativeSource AncestorType=ListView}" />
    ///       </MultiBinding>
    ///     </TextBlock.Text>
    ///   </TextBlock>
    /// </summary>
    public class IndexConverter : IMultiValueConverter
    {
        /// <summary>
        /// Returns the 1-based index of the ListViewItem as a string,
        /// or an empty string if inputs are invalid.
        /// </summary>
        public object Convert(object[] values, Type targetType, object parameter, CultureInfo culture)
        {
            // Extract ListViewItem and its parent ListView.
            var listViewItem = values[0] as ListViewItem;
            var listView = values[1] as ListView;

            if (listViewItem != null && listView != null)
            {
                // Calculate the zero-based index of the container.
                int index = listView.ItemContainerGenerator.IndexFromContainer(listViewItem);

                // Return as 1-based (human-friendly) index string.
                return (index + 1).ToString();
            }

            // Fallback if bindings not resolved.
            return string.Empty;
        }

        /// <summary>
        /// Not supported: this converter is intended for one-way bindings only.
        /// </summary>
        public object[] ConvertBack(object value, Type[] targetTypes, object parameter, CultureInfo culture)
        {
            throw new NotImplementedException();
        }
    }
}
