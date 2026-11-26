# GitHub repositories and releases

The portfolio and project repositories are published under [`digvijaypankar`](https://github.com/digvijaypankar). Each project is kept in its own repository.

| Project | Local folder | Repository |
| --- | --- | --- |
| Portfolio website | `D:\Digvijay\portfolio` | [digvijaypankar.github.io](https://github.com/digvijaypankar/digvijaypankar.github.io) |
| AutoBackupSoftware | `D:\Digvijay\AutoBackupSoftware` | [AutoBackupSoftware](https://github.com/digvijaypankar/AutoBackupSoftware) |
| Free RAM | `D:\Digvijay\Free RAM` | [Free-RAM](https://github.com/digvijaypankar/Free-RAM) |
| Sticker Printing Software | `D:\Digvijay\StickerPrintingSoftware` | [StickerPrintingSoftware](https://github.com/digvijaypankar/StickerPrintingSoftware) |
| WebToApp Studio | `D:\Digvijay\WebsiteToApk` | [WebToApp-Studio](https://github.com/digvijaypankar/WebToApp-Studio) |
| Face Detection Attendance | `D:\Digvijay\FaceDetection` | [FaceDetection-Attendance](https://github.com/digvijaypankar/FaceDetection-Attendance) |
| Date Changer Utility | `D:\Digvijay\DateChanger` | [Date-Changer-Utility](https://github.com/digvijaypankar/Date-Changer-Utility) |
| Home Automation | `D:\Digvijay\HomeAutomation` | [Home-Automation-Bluetooth](https://github.com/digvijaypankar/Home-Automation-Bluetooth) |

The portfolio website is available at [https://digvijaypankar.github.io/](https://digvijaypankar.github.io/). GitHub Pages serves the `main` branch from the repository root.

## Windows application releases

The portfolio links to each project's Releases page rather than a direct `.exe` URL. No matching `.exe` release asset is currently published. Build the application from its repository instructions, then attach the resulting executable to a GitHub Release using the filename expected by the project:

| Repository | Release asset filename |
| --- | --- |
| AutoBackupSoftware | `AutoBackupCopier.exe` |
| Free-RAM | `WindowsPCOptimizer.exe` |
| StickerPrintingSoftware | `WarehouseStickerPrinter.exe` |
| WebToApp-Studio | `WebToAppBuilder.exe` |
| Date-Changer-Utility | `DateChangerUtility.exe` |

Face Detection Attendance and Home Automation do not currently provide a Windows executable release.

## Publication safety

Each project repository has its own `.gitignore`. Keep local credentials, database configuration, biometric samples, virtual environments, generated builds, and executables out of commits. In particular, StickerPrintingSoftware's local `.env` and `db_config.json` contain database configuration and must remain local.
