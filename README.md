# 《雾都暗蚀：绯烬共犯》开场切片

浏览器里的第三人称开场：在白教堂药房走动，靠近老哈罗德交谈，选择写入旗标，再存档、读档。白教堂一场结束后，可以前往贝克街 221B。

对白来自已放行的 `V01_S01`、`V01_S02` 转换数据，正文不改写。数据路径见 [docs/CONTRACT.md](docs/CONTRACT.md) 和 [data/story/CONTRACT.md](data/story/CONTRACT.md)。

## 运行

需要 Node 22。

```sh
npm install
npm run dev
```

浏览器打开终端里给出的地址，默认 `http://127.0.0.1:5173/`。需要 WebGL。

生产预览：

```sh
npm run build
npm run preview
```

## 操作

- WASD 移动，按住鼠标拖动或点击画面后移动鼠标来转视角
- E 或点击「交谈」开始对白；对白中 E、Enter 或点击继续
- 出现选项时按 1、2、3，或点击选项
- 「保存」或 F5 写入本地存档；「读取」或 F9 读回位置、旗标和对白节点

存档在当前浏览器的 `localStorage`，键名 `fog_scarlet_save_v1`。
