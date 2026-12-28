# Run with Windows PowerShell 5.1 or later on Windows.
param(
    [string]$Port,
    [string]$LogPath
)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
[System.Windows.Forms.Application]::EnableVisualStyles()

$state = @{
    Serial = $null
    Pending = ''
    Events = 0
    Lines = 0
}

$form = [System.Windows.Forms.Form]::new()
$form.Text = 'xG26 | YES / NO - CMSIS-NN'
$form.StartPosition = 'CenterScreen'
$form.ClientSize = [System.Drawing.Size]::new(760, 510)
$form.MinimumSize = [System.Drawing.Size]::new(670, 420)
$form.Font = [System.Drawing.Font]::new('Segoe UI', 10)
$form.BackColor = [System.Drawing.Color]::FromArgb(241, 245, 249)

$toolbar = [System.Windows.Forms.FlowLayoutPanel]::new()
$toolbar.Dock = 'Top'
$toolbar.Height = 54
$toolbar.Padding = [System.Windows.Forms.Padding]::new(12, 10, 12, 0)
$toolbar.WrapContents = $false

$portLabel = [System.Windows.Forms.Label]::new()
$portLabel.Text = 'Serial port'
$portLabel.AutoSize = $true
$portLabel.Margin = [System.Windows.Forms.Padding]::new(3, 7, 6, 0)
$ports = [System.Windows.Forms.ComboBox]::new()
$ports.DropDownStyle = 'DropDownList'
$ports.Width = 95

$refresh = [System.Windows.Forms.Button]::new()
$refresh.Text = 'Refresh'
$refresh.AutoSize = $true
$connect = [System.Windows.Forms.Button]::new()
$connect.Text = 'Connect'
$connect.AutoSize = $true
$connection = [System.Windows.Forms.Label]::new()
$connection.AutoSize = $true
$connection.Margin = [System.Windows.Forms.Padding]::new(12, 7, 0, 0)
$connection.Text = 'Disconnected'
$toolbar.Controls.AddRange(@($portLabel, $ports, $refresh, $connect, $connection))

$summary = [System.Windows.Forms.Label]::new()
$summary.Dock = 'Top'
$summary.Height = 70
$summary.Padding = [System.Windows.Forms.Padding]::new(16, 7, 10, 0)
$summary.Font = [System.Drawing.Font]::new('Segoe UI Semibold', 19)
$summary.ForeColor = [System.Drawing.Color]::FromArgb(9, 90, 82)
$summary.Text = 'Waiting for YES / NO'

$details = [System.Windows.Forms.Label]::new()
$details.Dock = 'Top'
$details.Height = 40
$details.Padding = [System.Windows.Forms.Padding]::new(16, 0, 10, 0)
$details.Text = 'Say YES to turn LED0 on or NO to turn it off.'

$terminal = [System.Windows.Forms.RichTextBox]::new()
$terminal.Dock = 'Fill'
$terminal.ReadOnly = $true
$terminal.DetectUrls = $false
$terminal.WordWrap = $false
$terminal.Font = [System.Drawing.Font]::new('Consolas', 10)
$terminal.BackColor = [System.Drawing.Color]::FromArgb(15, 23, 42)
$terminal.ForeColor = [System.Drawing.Color]::FromArgb(226, 232, 240)
$form.Controls.AddRange(@($terminal, $details, $summary, $toolbar))

function Add-MonitorLine([string]$Line) {
    $entry = '[{0:HH:mm:ss}] {1}' -f (Get-Date), $Line
    if ($terminal.TextLength -gt 60000) {
        $firstBreak = $terminal.Text.IndexOf("`n", 12000)
        if ($firstBreak -ge 0) {
            $terminal.Select(0, $firstBreak + 1)
            $terminal.SelectedText = ''
        }
    }
    $terminal.AppendText("$entry`n")
    $terminal.SelectionStart = $terminal.TextLength
    $terminal.ScrollToCaret()
    if ($LogPath) { [System.IO.File]::AppendAllText($LogPath, "$entry`r`n") }
}

function Receive-MonitorLine([string]$Line) {
    $Line = $Line.TrimEnd("`r")
    if (-not $Line.Trim()) { return }
    $state.Lines++
    Add-MonitorLine $Line
    if ($Line -match '^Heard\s+(?<label>\w+)\s+\((?<score>\d{1,3})\)\s*@(?<uptime>\d+)ms\s*$') {
        $state.Events++
        $summary.Text = $Matches.label.ToUpperInvariant()
        $details.Text = 'Score {0}/255  |  Device time {1} ms  |  {2} detections' -f $Matches.score, $Matches.uptime, $state.Events
    }
    $connection.Text = '{0} / 115200  |  {1} lines received' -f $state.Serial.PortName, $state.Lines
}

function Update-PortList {
    $selection = $ports.SelectedItem
    $ports.Items.Clear()
    foreach ($name in ([System.IO.Ports.SerialPort]::GetPortNames() | Sort-Object)) {
        [void]$ports.Items.Add($name)
    }
    if ($selection -and $ports.Items.Contains($selection)) {
        $ports.SelectedItem = $selection
    } elseif ($Port -and $ports.Items.Contains($Port)) {
        $ports.SelectedItem = $Port
    } elseif ($ports.Items.Count -eq 1) {
        $ports.SelectedIndex = 0
    }
}

function Disconnect-Port {
    if ($state.Serial) {
        try { $state.Serial.Dispose() } finally { $state.Serial = $null }
    }
    $state.Pending = ''
    $ports.Enabled = $true
    $refresh.Enabled = $true
    $connect.Text = 'Connect'
    $connection.Text = 'Disconnected'
}

function Connect-Port([string]$Name) {
    $serial = [System.IO.Ports.SerialPort]::new($Name, 115200, 'None', 8, 'One')
    try {
        $serial.DtrEnable = $true
        $serial.RtsEnable = $true
        $serial.Open()
    } catch {
        $serial.Dispose()
        Add-MonitorLine "Cannot open ${Name}: $($_.Exception.GetBaseException().Message)"
        return
    }
    $state.Serial = $serial
    $state.Lines = 0
    $state.Events = 0
    $summary.Text = 'Waiting for YES / NO'
    $details.Text = 'Say YES to turn LED0 on or NO to turn it off.'
    $ports.Enabled = $false
    $refresh.Enabled = $false
    $connect.Text = 'Disconnect'
    $connection.Text = "$Name / 115200  |  Waiting for data"
    Add-MonitorLine "Opened $Name (115200, 8N1)."
}

$poll = [System.Windows.Forms.Timer]::new()
$poll.Interval = 100
$poll.Add_Tick({
    if (-not $state.Serial) { return }
    try { $chunk = $state.Serial.ReadExisting() } catch {
        Add-MonitorLine "Serial read failed: $($_.Exception.GetBaseException().Message)"
        Disconnect-Port
        return
    }
    if (-not $chunk) { return }
    $lines = ($state.Pending + $chunk).Split("`n")
    for ($index = 0; $index -lt $lines.Length - 1; $index++) {
        Receive-MonitorLine $lines[$index]
    }
    $state.Pending = $lines[-1]
    if ($state.Pending.Length -gt 4096) { $state.Pending = '' }
})

$refresh.Add_Click({ Update-PortList })
$connect.Add_Click({
    if ($state.Serial) {
        Disconnect-Port
        Add-MonitorLine 'Port closed.'
    } elseif ($ports.SelectedItem) {
        Connect-Port $ports.SelectedItem
    } else {
        $connection.Text = 'Select the kit COM port'
    }
})
$form.Add_Shown({
    Update-PortList
    if ($Port) {
        if ($ports.Items.Contains($Port)) { Connect-Port $Port }
        else { Add-MonitorLine "$Port was not found. Plug in the kit and refresh." }
    }
    $poll.Start()
})

try { [void]$form.ShowDialog() } finally {
    $poll.Dispose()
    Disconnect-Port
    $form.Dispose()
}

