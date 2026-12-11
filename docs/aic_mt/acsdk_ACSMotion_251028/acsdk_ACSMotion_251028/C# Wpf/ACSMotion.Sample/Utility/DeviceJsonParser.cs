using ACSMotion.Sample.Model;
using Newtonsoft.Json.Linq;
using Newtonsoft.Json;
using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using System.Threading.Tasks;

namespace ACSMotion.Sample.Utility
{
    public static class DeviceJsonParser
    {
        public static IEnumerable<DeviceInfo> ParseDevices(JsonTextReader reader, ref bool isCompleted)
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

        public static DeviceInfo ParseDeviceInfo(JObject jObject, ref bool isCompleted)
        {
            var result = jObject["result"];
            if (result == null) return null;

            var description = result["description"]?.ToString();
            if (description != "found device")
            {
                if (description == "finish") isCompleted = true;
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

        public static Adapter ParseAdapter(JToken adapterToken)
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

        public static DeviceProperty ParseDeviceProperty(JToken propertyToken)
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
    }


}
