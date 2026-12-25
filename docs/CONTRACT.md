# 开场切片数据契约

运行时按本契约读数据。剧本转换和场景白盒都往这些路径写。对白正文只许来自已放行剧本，不许另写情节句子。

坐标：米。Y 向上。角色站在 `y = 0` 的地面上。`yaw` 为绕 Y 的弧度，`0` 朝向 `-Z`。

## 目录

| 路径 | 谁写 | 作用 |
| --- | --- | --- |
| `data/story/manifest.json` | 剧本 | 入口场次和已转换场次路径。运行时优先读这份 |
| `data/story/scenes/<scene_id>.json` | 剧本 | 已放行场次。可以是转换后的运行时 JSON，也可以是 Drive 上的 schema 4.4。正文不改 |
| `data/story/index.json` | 运行时 | 没有 `manifest.json` 时的后备清单 |
| `data/world/play.json` | 运行时先放一版，场景可改站位 | 地图、出生点、可交谈的人、出口 |
| `assets/maps/<file>.glb` | 场景 | 可选。清单列出且运行时地图 id 对得上就加载，没有就用程序白盒 |
| `assets/characters/<char_id>.glb` | 场景 | 可选。有文件就加载，没有就用胶囊占位。旧路径 `assets/chars/` 仍可作后备 |
| `assets/manifest.json` | 场景 | 每个提交进仓库的模型：`path` 或 `files`、许可、来源。运行时只加载这里列出的 GLB |

`<scene_id>` 用剧本里的 id，例如 `V01_S01`。`<map_id>`：白教堂是 `whitechapel`，日间 221B 是 `baker_221b`，其余地图用该场 `location_id` 去掉 `LOC_` 后的小写。不同的 `location_id` 不合并。`<char_id>` 用剧本人物 id。

`assets/manifest.json` 的每一项至少包含：

```json
{ "id": "LOC_whitechapel_apothecary", "files": ["assets/maps/whitechapel_apothecary.glb"], "license": "MIT", "source": "作者或来源页" }
```

白教堂对应 `whitechapel`，日间和夜间 221B 都读 `baker_street_221b.glb`，苏格兰场外围读 `scotland_yard.glb`，克勒肯维尔茶棚读 `clerkenwell_teashed.glb`。其余已提交的 V01 地图按文件名加载。苏格兰场档案室、证物廊等没有对应 GLB 的地点继续用程序白盒。

## 场次 JSON

优先读剧本同事写下的转换结果，说明在 `data/story/CONTRACT.md`。转换文件把节点放在顶层 `nodes`，说话人用 `speaker_label`，并带 `next_scene_id`。

若文件仍是已放行的 schema 4.4，运行时从 `scenes[0].nodes` 读取。两种文件都认这些字段：

- `scene_id`、`entry_node_id`、`scenes[0].nodes`
- 节点 `type`：`narration`、`action`、`inner_thought`、`dialogue`、`choice`
- 普通节点：`node_id`、`speaker_name`、`text`、`next_node_id`，结束节点带 `end_type: "scene_end"`
- 选择节点：`prompt`、`options[]`
- 选项：`choice_id`、`text`、`conditions`、`effects`、`next_node_id`
- 效果里 `type: "flag"` 的 `flag_id` 与 `value` 写入存档
- 选项 `conditions` 为空，或每条都能在当前旗标上成立，才显示。条件对象认 `flag_id` 与可选的 `value`（缺省为 `true`）

不要改 `text`、`prompt`、选项句子或旗标名。

## `data/story/index.json`

```json
{
  "entry_scene": "V01_S01",
  "scenes": {
    "V01_S01": "data/story/scenes/V01_S01.json",
    "V01_S02": "data/story/scenes/V01_S02.json",
    "V01_S09": "data/story/scenes/V01_S09.json",
    "V01_S15": "data/story/scenes/V01_S15.json"
  }
}
```

后续已放行场次按同样方式追加。没有写进 `scenes` 的文件，运行时不会去读。

## `data/world/play.json`

```json
{
  "start_map": "whitechapel",
  "maps": {
    "whitechapel": {
      "title_from_scene": "V01_S01",
      "player_spawn": { "position": [0, 0, 3.4], "yaw": 0 },
      "talk": [
        {
          "char_id": "char_npc_harold",
          "scene_id": "V01_S01",
          "position": [0, 0, -1.1],
          "yaw": 3.1416,
          "radius": 2.4
        }
      ],
      "exits": [
        {
          "id": "to_baker",
          "position": [0, 0, 6.2],
          "radius": 1.6,
          "to_map": "baker_221b",
          "requires_scene": "V01_S01"
        }
      ]
    }
  }
}
```

- `talk[].scene_id` 或 `talk[].scenes[].id` 必须能在已放入的场次文件里找到。同一个人可以按顺序列出多场：先播尚未完成、且 `requires_scene` 已完成的那一场。
- 靠近 `radius` 内按交谈键，播放该场。一场只在尚未完成时开新对白；完成后仍可再读，不再改已写下的旗标，除非玩家重新选了另一项。
- `exit_pad` 是离开这块地图的位置。站在垫上按交谈键离开：只有一个已解锁去处时直接过去，有多个时列出目的地。按钮文字用目的地第一场的 `location`。
- `exits[].requires_scene` 表示该场已经走到 `scene_end` 才能去这个 `to_map`。
- 场景同事改坐标时，只改 `play.json` 里的数字，并保持 `char_id`、`scene_id`、`map` id 不变。若提交了 GLB，模型原点与这些坐标同一套米制。

## 存档

浏览器 `localStorage`，键名 `fog_scarlet_save_v1`。

```json
{
  "version": 1,
  "map": "whitechapel",
  "player": { "x": 0, "y": 0, "z": 3.4, "yaw": 0 },
  "flags": { "v01_s01_harold_soft_probe": true },
  "completed_scenes": ["V01_S01"],
  "dialogue": null
}
```

对白进行中时，`dialogue` 为 `{ "scene_id": "V01_S01", "node_id": "V01_S01_C1" }`。读档回到该节点。未知字段忽略；缺字段用默认值。

## 操作

WASD 移动，鼠标转视角，E 交谈或推进对白，数字键选选项，F5 或界面按钮存档，F9 读档。
