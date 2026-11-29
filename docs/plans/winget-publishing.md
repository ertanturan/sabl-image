# WinGet publishing

1. Make the repository public and enable immutable releases.
2. Run Publish Windows installer on master and merge its release-record PR manually.
3. Download WinGet Manifest Creator from https://aka.ms/wingetcreate/latest.
4. Run `wingetcreate new <public-installer-url>` and choose package identifier SABL.SimpleImages. Use the release installer URL, MIT licence and repository URL.
5. Submit the first manifest to microsoft/winget-pkgs and wait for approval. Verify `winget show --id SABL.SimpleImages --exact` succeeds.
6. Configure repository secret WINGET_PAT with permission to submit WinGet updates and set repository variable WINGET_ENABLED=true.
7. Later stable releases trigger the existing WinGet update workflow. Do not enable it before the initial manifest is accepted.

Smoke-test the installed viewer with JPEG, PNG, HEIC, AVIF, JPEG XL, multi-frame GIF, and camera RAW files. Check launch, default-app registration and a subsequent one-click update.
