using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using System.Threading.Tasks;

namespace ACSMotion.Sample.Enums
{
    public enum ACError
    {
        // General Errors
        ERROR_FREEFAIL                 = -1000,
        ERROR_NOFILE                   = -1001,
        ERROR_NULL                     = -1002,
        ERROR_PARSING                  = -1003,
        ERROR_TIMEOUT                  = -1004,
        ERROR_FAIL                     = -1005,
        ERROR_NOT_SUPPORTED_CATEGORY   = -1006,
        ERROR_NOT_SUPPORTED_PARAMETER  = -1008,
        ERROR_LENGTH                   = -1009,
        ERROR_OPENFAIL                 = -1010,
        ERROR_NOT_DEFINED              = -1011,
        ERROR_PARSING_JSON             = -1012,
        ERROR_CHANGE_FAIL              = -1013,
        ERROR_INDEX                    = -1014,
        ERROR_UNKNOWN                  = -1015,

        // Serial Error
        ERROR_SERIAL_ERROR             = -1,

        // Modbus Errors
        ERROR_CRC16                    = -1100,
        ERROR_MODBUS_01                = -1101,
        ERROR_MODBUS_02                = -1102,
        ERROR_MODBUS_03                = -1103,
        ERROR_MODBUS_04                = -1104,
        ERROR_MODBUS_05                = -1105,
        ERROR_MODBUS_06                = -1106,
        ERROR_MODBUS_0A                = -1107,
        ERROR_MODBUS_0B                = -1108,
        ERROR_MODBUS_00                = -1109,

        // Checksum Error
        ERROR_CHECKSUM                 = -1120,

        // Model Error
        ERROR_MODEL                    = -1200,

        // gRPC Errors
        ERROR_TRANSIENT_FAIL           = -1300,
        ERROR_BUSY                     = -1301,
        ERROR_SHUTDOWN                 = -1302,
        ERROR_WRITE_FAIL               = -1303,
        ERROR_CHANNEL_CONNECTING       = -1305
    }

}
