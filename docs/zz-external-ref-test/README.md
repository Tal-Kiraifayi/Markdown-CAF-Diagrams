# Throwaway test: an SVG that links its icon instead of embedding it

Temporary; removed before the pull request is final. The SVG below points at `../../icons/azure-v25/10084-icon-service-Firewalls.svg` with an `<image href>`. If GitHub shows only the text and no firewall icon, an SVG shown through an image tag can't load external files, and icons must be embedded.

![External icon reference test](test.svg)

Control, the same icon file referenced directly: <img src="../../icons/azure-v25/10084-icon-service-Firewalls.svg" width="48" alt="Firewall">
