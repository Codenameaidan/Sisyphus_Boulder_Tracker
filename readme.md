Philosophy: This is a utility program which stores tasks as "Boulders". Essentially, the idea is that many tasks in our day to day are not one-off, but instead repeat forever. We have to vacuum, do the dishes, dust, change our carbon monoxide alarm batteries. Like Sisyphus, we are compelled to push these boulders up the hill, only to watch them roll down again and again. At least with this application, we can track them, and know we have not allowed them to roll far beyond our grasp.

## Configuration

By default, boulders are saved to `data/boulders.json` next to the script. To use a different file, set the `SBT_DATA_FILE` environment variable:

```
SBT_DATA_FILE=~/Dropbox/Apps/SBT/boulders.json python3 main.py
```
