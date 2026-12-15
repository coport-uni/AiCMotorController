# Leave SLAN_2 idle, then ping SLAN_2 (192.168.1.141) and SLAN_1 (192.168.1.140)
# and record the MAC address the PC holds for .141 at each try. Network reads
# only; nothing reaches the motor drivers. Issue #18.
param([int]$IdleSeconds = 90, [int]$Tries = 20)
"idle {0} s from {1:HH:mm:ss}" -f $IdleSeconds, (Get-Date)
Start-Sleep -Seconds $IdleSeconds
foreach ($i in 1..$Tries) {
    $ok2 = Test-Connection 192.168.1.141 -Count 1 -Quiet
    $n = Get-NetNeighbor -IPAddress 192.168.1.141 -ErrorAction SilentlyContinue
    $ok1 = Test-Connection 192.168.1.140 -Count 1 -Quiet
    "{0:D2} {1:HH:mm:ss} 141={2} mac={3} state={4} | 140={5}" -f $i, (Get-Date), [int]$ok2, $n.LinkLayerAddress, $n.State, [int]$ok1
}
