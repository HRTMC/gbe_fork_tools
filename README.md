## What is this ?
This is a command line tool to generate the `steam_settings` folder for the emu,  
you need a Steam account to grab most info, but you can use an anonymous account with limited access to Steam data.  

<br/>

## Usage
```bash
generate_emu_config [options] <app id 1> [app id 2] [app id 3] ...
```  

---

### Available **\[options\]**
To get all available options, run the tool without any arguments.  

---

### Login:
You'll be asked each time to enter your username and password, but you can automate this prompt.  

* You can create a file called `my_login.txt` beside this tool with the following data:  
  - Your **username** on the **first** line
  - Your **password** on the **second** line  

  **But beware though of accidentally distributing your login data when using this file**.  
  ---  
* You can define these environment variables, note that these environment variables will override the file `my_login.txt`:  
  - `GSE_CFG_USERNAME`
  - `GSE_CFG_PASSWORD`  

  When defining these environment variables in a script, take care of special characters.  
  
  Example for Windows:
  ```shell
  set GSE_CFG_USERNAME=my_username
  set GSE_CFG_PASSWORD=123 abc
  generate_emu_config.exe 480
  ```

  Example for Linux:
  ```shell
  export GSE_CFG_USERNAME=my_username
  export GSE_CFG_PASSWORD=123 abc
  ./generate_emu_config 480
  ```

---

### Downloading data for new apps/games and defining extra account IDs:  
The script uses public Steam IDs (in Steam64 format) of apps/games owners in order to query the required info, such as achievement data.  
By default, it has a built-in list of public users IDs, and you can extend this list by creating a file called `top_owners_ids.txt` beside the script, then add each new ID in Steam64 format on a separate line.  

When you login with a non-anonymous account, its ID will be added to the top of the list.  

<br/>

---

### Controller configuration:
The tool downloads the Steam Input configuration of the app (the `.vdf` files) and converts it to `steam_settings/controller/*.txt`.  
It can also be used on its own with `.vdf` files: `parse_controller_vdf xbox_controller_config.vdf [ps4_controller_config.vdf] ...`  

* Every **action set** and every **action set layer** of the `.vdf` gets a file, the same format for both.  
  Layers are put on top of an action set by the game (for example a quick menu on top of the on-foot controls), for every input that the layer binds the layer replaces the binding of the action set below it.  
  The inputs that the layer doesn't bind keep the bindings of the action set below it, also when the layer has the source (for example the triggers) without any binding:
  a game can ask for the actions of the action set below while its layer is active (the terrain manipulator of No Man's Sky uses the triggers and the bumpers of the on-foot controls with its layer).  
  This needs an emu version that supports action set layers.  
* The touchpad click of the PlayStation configs is written as `CLICK`.  
  On a controller without a touchpad the emu uses its Back button for `CLICK`, so the PlayStation configs can be used with any controller.  
* The rear buttons (`button_back_left`, `button_back_right`, `button_back_left_upper`, `button_back_right_upper`, the paddles of the Xbox Elite / DualSense Edge / Steam Deck / Steam Controller) are written as `LPADDLE2`, `RPADDLE2`, `LPADDLE1` and `RPADDLE1` (1 is the upper one).  
  The PlayStation configs bind extra actions to them, shortcuts of actions that are also bound to a normal button (for example `jump` on the right rear button and on Cross).  
  They are not mapped to the face buttons: that bound these actions twice and made the actions of the face buttons trigger together with them (jump on Square which is interact).  
  A controller without these buttons just doesn't send them. This needs an emu version that supports the paddle buttons.  
* The builtin Steam action `controller_action SCREENSHOT` (the Share button of the PlayStation configs) is written as `SCREENSHOT`, the emu takes a screenshot with the overlay for it.  
* `-con_type=<type>` selects which controller configuration to use when the app has several: `xbox360`, `xboxone`, `steamcontroller`, `ps4`, `ps5`.  
  By default the Xbox/Steam controller ones are used, the PlayStation ones (`ps4`, `ps5`) are only used when there is nothing else.  
* When a controller config was generated, `configs.app.ini` also gets an `[app::controller]` section with the controller options of the emu: `steam_input`, `use_sdl`, `type`, `back_as_touchpad`, `sdl_touchpad_as_back`, `sdl_ps3_driver`, `screenshot_action`, `guide_shows_overlay`, `rumble_strength`, `rumble_swap_motors`.  
  `type` is `PS4`/`PS5` when the PlayStation config was used.  

The tests of the converter can be run with `python -m unittest test_parse_controller_vdf -v` from the folder `controller_config_generator`.  

<br/>

---

## Attributions and credits

* Windows icon by: [FroyoShark](https://www.iconarchive.com/artist/froyoshark.html)  
  license: [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/)  
  Source: [icon archive: Steam Icon](https://www.iconarchive.com/show/enkel-icons-by-froyoshark/Steam-icon.html)  
