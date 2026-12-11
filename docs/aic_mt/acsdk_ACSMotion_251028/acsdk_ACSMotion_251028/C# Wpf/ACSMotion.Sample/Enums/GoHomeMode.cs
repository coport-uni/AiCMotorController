using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.Linq;
using System.Text;
using System.Threading.Tasks;

namespace ACSMotion.Sample.Enums
{
    public enum GoHomeMode
    {
        [Description("Home Search")]
        HomeSearch,

        [Description("Limit Home Search")]
        LimitHomeSearch,

        [Description("ZeroPoint Home Search")]
        ZeroPointHomeSearch,

        [Description("Torque Home Search")]
        TorqueHomeSearch
    }
}
