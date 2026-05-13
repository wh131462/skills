# 公众号编辑器填充指南

## 编辑器结构

微信公众号后台编辑器 (`mp.weixin.qq.com`) 使用以下结构：

- **标题**：`<textarea id="title">` — 用 `.value` 设置，触发 `input` + `change` 事件
- **正文**：`#ueditor_0 .ProseMirror` — contenteditable div，使用 ClipboardEvent paste 插入 HTML

## 填充标题

```javascript
const title = document.querySelector('#title');
title.focus();
title.value = '你的标题';
title.dispatchEvent(new Event('input', {bubbles: true}));
title.dispatchEvent(new Event('change', {bubbles: true}));
```

## 填充正文

正文编辑器是 ProseMirror，不能直接设置 innerHTML。通过模拟粘贴事件插入：

```javascript
const editor = document.querySelector('#ueditor_0 .ProseMirror');
editor.focus();

// 移动光标到末尾（追加内容时）
const sel = window.getSelection();
sel.selectAllChildren(editor);
sel.collapseToEnd();

// 构造粘贴事件
const html = '<p>段落内容</p><p><br></p><p><strong>加粗段落</strong></p>';
const clipboardData = new DataTransfer();
clipboardData.setData('text/html', html);
const pasteEvent = new ClipboardEvent('paste', {
  clipboardData: clipboardData,
  bubbles: true,
  cancelable: true
});
editor.dispatchEvent(pasteEvent);
```

## 注意事项

- 正文较长时分批粘贴（每批 2-3 段），避免单次 HTML 过大
- 每批粘贴前先 `collapseToEnd()` 确保追加到末尾
- 段落间空行用 `<p><br></p>` 表示
- 加粗用 `<strong>` 标签
- 填充完成后滚动到顶部检查标题和开头
