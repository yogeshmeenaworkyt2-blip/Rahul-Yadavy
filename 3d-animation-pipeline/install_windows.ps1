# Windows par (apni PC pe, professional render ke liye):
# PowerShell me:  Set-ExecutionPolicy -Scope Process Bypass; .\install_windows.ps1
# Blender ka latest LTS blender.org se bhi install kar sakte ho — winget convenient hai.
winget install --id BlenderFoundation.Blender -e --accept-package-agreements --accept-source-agreements
winget install --id Gyan.FFmpeg -e --accept-package-agreements --accept-source-agreements
winget install --id Python.Python.3.13 -e --accept-package-agreements --accept-source-agreements

blender --version
ffmpeg -version | Select-Object -First 1
python --version
Write-Host "Note: GPU hai to Blender Preferences > System me Cycles GPU (OptiX/CUDA/HIP) on karna, warna CPU render slow hoga."
