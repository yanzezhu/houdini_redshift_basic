将这些脚本放在~/houdini20.5/python3.11libs/下
注意把文件路径改成你的

注意python3.11libs的3.11应该与你的python版本一致

你可以在houdini中的python shell通过
```
import sys
print(sys.version)
```
查看你的houdini python版本

然后在houdini中新建shelve tool，脚本分别为

```
import hdri_browser
hdri_browser.show_browser()


import model_browser
model_browser.show_browser()

import rs_material_browser
rs_material_browser.show_browser()
```
![toolshelf](fig/toolshelf.png)
![material](fig/material.png)
![model](fig/model.png)
![hdri](fig/hdri.png)