param([Parameter(Mandatory=$true)][string]$OutputPath, [switch]$NativeDetails)
$ErrorActionPreference = 'Stop'
$assemblyPath = 'C:\Program Files (x86)\Steam\steamapps\common\DayZ Tools\Bin\AddonBuilder\AddonBuilder.exe'
[AppDomain]::CurrentDomain.add_ReflectionOnlyAssemblyResolve([ResolveEventHandler]{
    param($sender,$eventArgs)
    try { return [Reflection.Assembly]::ReflectionOnlyLoad($eventArgs.Name) }
    catch {
        $localName = ([Reflection.AssemblyName]::new($eventArgs.Name)).Name + '.dll'
        return [Reflection.Assembly]::ReflectionOnlyLoadFrom((Join-Path (Split-Path $assemblyPath) $localName))
    }
})
$assembly = [System.Reflection.Assembly]::ReflectionOnlyLoadFrom($assemblyPath)
$ops = @{}
foreach ($field in [System.Reflection.Emit.OpCodes].GetFields()) {
    $op = $field.GetValue($null)
    if ($op -is [System.Reflection.Emit.OpCode]) { $ops[[int]$op.Value -band 65535] = $op }
}
$lines = [System.Collections.Generic.List[string]]::new()
$lines.Add('Assembly SHA256: ' + (Get-FileHash -LiteralPath $assemblyPath -Algorithm SHA256).Hash)
$flags = [Reflection.BindingFlags]'Public,NonPublic,Static,Instance,DeclaredOnly'
$typeNames = @('AddonBuilder.BuilderCommandLine','AddonBuilder.BuilderConfiguration','AddonBuilder.Program','AddonBuilder.Tasks.TextureHeaderBinazrizeTask','AddonBuilder.Builder')
if ($NativeDetails) { $typeNames = @($assembly.GetTypes() | Where-Object { $_.FullName -match 'BinarizeTask|TextureHeaderBinazrizeTask' } | ForEach-Object { $_.FullName }) }
foreach ($typeName in $typeNames) {
    $type = $assembly.GetType($typeName, $true)
    $methods = @($type.GetConstructors($flags)) + @($type.GetMethods($flags))
    foreach ($method in $methods) {
        if (-not $NativeDetails -and $method.Name -notin @('.ctor','Parse','RunComandLineApp')) { continue }
        $body = $method.GetMethodBody()
        if (-not $body) { continue }
        $lines.Add("METHOD $typeName::$($method.Name)")
        $bytes = $body.GetILAsByteArray(); $cursor = 0
        while ($cursor -lt $bytes.Length) {
            $offset = $cursor; $key = [int]$bytes[$cursor]; $cursor++
            if ($key -eq 254) { $key = 65024 + [int]$bytes[$cursor]; $cursor++ }
            $op = $ops[$key]; if (-not $op) { throw "Unknown opcode $key" }
            $operand = ''; $count = 0
            switch ($op.OperandType.ToString()) {
                'InlineNone' { }
                'ShortInlineBrTarget' { $count=1 }
                'ShortInlineI' { $count=1 }
                'ShortInlineVar' { $count=1 }
                'InlineVar' { $count=2 }
                'InlineI8' { $count=8 }
                'InlineR' { $count=8 }
                'InlineSwitch' { $count=4+4*[BitConverter]::ToInt32($bytes,$cursor) }
                default { $count=4 }
            }
            if ($count -gt 0) {
                $operand = [BitConverter]::ToString($bytes,$cursor,$count)
                if ($op.OperandType.ToString() -eq 'InlineString') {
                    $operand = $method.Module.ResolveString([BitConverter]::ToInt32($bytes,$cursor))
                } elseif ($op.OperandType.ToString() -in @('InlineMethod','InlineField','InlineType','InlineTok')) {
                    try { $operand = $method.Module.ResolveMember([BitConverter]::ToInt32($bytes,$cursor)).ToString() } catch { }
                }
                $cursor += $count
            }
            $lines.Add(('{0:X4} {1} {2}' -f $offset,$op.Name,$operand))
        }
    }
}
if (Test-Path -LiteralPath $OutputPath) { throw 'Output already exists' }
[IO.File]::WriteAllLines($OutputPath,$lines,[Text.UTF8Encoding]::new($false))
Write-Output "Read-only IL dump: $OutputPath ($($lines.Count) lines)"
