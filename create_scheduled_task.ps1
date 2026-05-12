$action = New-ScheduledTaskAction -Execute "D:\flight_bi_project\run_etl.bat"
$trigger = New-ScheduledTaskTrigger -Daily -At "02:00AM"
$principal = New-ScheduledTaskPrincipal -UserId "SYSTEM" -LogonType ServiceAccount
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries

Register-ScheduledTask -TaskName "FlightDelayETL" `
    -Action $action `
    -Trigger $trigger `
    -Principal $principal `
    -Settings $settings `
    -Description "Daily ETL for Flight Delay BI Platform"

Write-Host "Scheduled task 'FlightDelayETL' created successfully!"
Write-Host "It will run daily at 2:00 AM"