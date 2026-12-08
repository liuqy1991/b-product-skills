# 测试账号与权限信息采集

## 面向用户的方式

普通用户不需要理解 JSON、YAML、环境变量或数据权限对象。只强制询问以下四项：

```text
请提供：
1. 测试网址
2. 用户名
3. 密码
4. 从哪个登录端/入口登录

如果知道账号角色、数据范围或用途，也可以补充；不知道可以不提供。
```

如果用户已经提供一部分，只追问缺少的部分，例如：

```text
网址和 user1 的凭据已收到，user1 从内部业务端登录。还缺：
- 管理员账号的密码
- external01 从哪个登录端进入
```

不要回复“请提供一份 JSON 配置”或“请按 YAML 格式填写”。

## 内部结构化

用户回答后，执行者可以在内部整理为等价结构：

```json
{
  "system": {
    "name": "示例系统",
    "portals": [
      {
        "key": "internal",
        "name": "内部业务端",
        "url": "http://...",
        "login_method": "账号密码/SSO"
      },
      {
        "key": "external",
        "name": "外部合作方门户",
        "url": "http://...",
        "login_method": "外部SSO"
      }
    ],
    "data_dimensions": ["组织", "业务单元", "外部合作方", "部门"]
  },
  "accounts": [
    {
      "key": "admin",
      "username": "admin",
      "password": "<runtime-only>",
      "portal": "内部业务端",
      "roles_observed": ["管理员"],
      "permissions_observed": ["用户管理", "权限配置", "全部业务页面"],
      "data_scope_observed": ["全部测试租户/组织"]
    },
    {
      "key": "user1",
      "username": "user1",
      "password": "<runtime-only>",
      "portal": "内部业务端",
      "roles_observed": ["普通用户", "直接经理"],
      "permissions_observed": ["业务页面", "审批页面"],
      "data_scope_observed": ["组织A"]
    }
  ],
  "scenario_account_map": {
    "内部业务操作": "user1",
    "外部合作方补录": "external-user1",
    "管理员权限配置": "admin"
  }
}
```

该结构是执行记录，不是用户必须提交的输入格式。`roles_observed`、`permissions_observed` 和 `data_scope_observed` 可以通过实际系统识别得到。

## 凭据处理

- 优先将密码放入当次进程的环境变量或安全凭据系统。
- 不在聊天总结中复述密码。
- 不写入 Excel、Word、截图、日志、技能文件或普通 Git 文件。
- 结构化记录中的密码应替换为 `<runtime-only>` 或安全引用。
- 测试结束后清理临时凭据和浏览器会话。

## 缺失与冲突

- 缺少账号时，明确说明阻塞了哪些用例。
- 账号无法执行目标功能时，询问是否有具备该功能的测试账号，不根据账号名称臆测权限。
- 用户只提供一个登录端时，询问是否存在外部合作方门户、移动端、运维或其他外部入口。
- 用户没有提供角色或数据范围时，不阻塞测试；通过实际菜单、按钮、列表数据和权限结果识别。
- 用户提供的角色和系统实际角色不一致时，记录差异并以实际权限结果为准。
- 无法确认数据范围时，不得擅自扩大测试数据访问范围。
