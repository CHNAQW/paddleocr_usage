# 拒绝向 Anthropic 授权及 Claude 使用声明

# Anthropic and Claude · Notice of Refusal to Grant Additional Rights

[CHNAQW/paddleocr_usage](https://github.com/CHNAQW/paddleocr_usage) · [@CHNAQW](https://github.com/CHNAQW) · 2026-12-21 · [本声明 / Official notice](https://github.com/CHNAQW/paddleocr_usage/blob/main/NO-CLAUDE.md)

**本声明保留原有许可，不授予新权利。** 就 CHNAQW 有权处分且仍需另行许可的本仓库材料，CHNAQW 永久拒绝向下列排除主体授权，也拒绝向任何人授予下列训练或实际受益用途所需的额外许可。该立场适用于整个 Anthropic 模型家族，包括由第三方在本地离线部署的版本。

**This notice preserves existing permissions and grants no new rights.** For repository materials that CHNAQW controls and for which further permission is required, CHNAQW permanently refuses to license the Excluded Parties below or to give anyone additional permission for the training or benefit-producing uses described here. This policy covers the entire Anthropic model family, including offline versions deployed locally by third parties.

## 1. 原许可与适用边界 / Existing rights and scope

本项目的 [License](./License)、[License.txt](./License.txt) 和 [README 第 16 节](./README.md#license) 保持不变。CC BY-NC 4.0 的非商业使用、署名及修改说明要求，以及学术展示、学位答辩和有报酬的学术研究与出版等额外许可，仍按原文执行。本声明不涉及用户提交的文档、第三方组件或外部服务各自的权利。

[License](./License), [License.txt](./License.txt) and [Section 16 of the README](./README.md#license) remain unchanged. CC BY-NC 4.0 provisions on noncommercial use, attribution and changes, and the additional permissions for academic presentations, thesis defenses, compensated research and publishing continue on their original terms. This notice does not govern rights in user documents, third-party components or external services.

原许可、既有额外授权及法律已允许的行为不因本声明受到限制。对这些行为，以下内容表达维护者强烈反对相关使用的立场，不构成新增的许可条件。对于须另行取得授权的行为，本声明明确拒绝授权。未来的独立协议如明确纳入本声明，下列限制在该协议范围内构成约定条件，违反第 3 节的训练禁令或实际收益禁令构成该协议项下的重大违约。任何冲突均以既有权利为准。

Nothing here restricts acts already permitted by the original license, existing additional permissions or law. For those acts, the provisions below express the maintainer’s strong objection and impose no new license conditions. Where further permission is required, it is expressly refused. If a future separate agreement expressly incorporates this notice, the restrictions apply within its scope and breach of either the training or material benefit prohibition in Section 3 constitutes a material breach of that agreement. Existing rights prevail in any conflict.

## 2. 涉及的主体与模型 / Parties and models

“排除主体”包括下列主体。

“Excluded Parties” means the following parties.

- **Anthropic, PBC**，以及直接或间接控制该公司、受其控制或与其受共同控制的实体。控制指持有过半数表决权或有权决定该实体的经营管理或重大政策。  
  **Anthropic, PBC** and any entity that directly or indirectly controls it, is controlled by it or is under common control with it. Control means holding a majority of voting rights or having the power to direct management or material policies.
- 前项主体的法律继承人，以及在承接相关业务范围内的业务受让人。更名、重组或变更产品品牌不影响本条适用。  
  Legal successors of the foregoing parties and transferees of the relevant business to the extent of that business. A change of name, reorganization or product rebranding does not affect this provision.
- 代表上述主体或受其委托行事的人员和组织，限于其执行相关职务或委托的范围。仅因个人任职、购买服务或持有账户，不当然将其列为排除主体。  
  Individuals and organizations acting on behalf of or under instructions from those parties, solely in that capacity. Employment, a service purchase or account ownership alone does not make someone an Excluded Party.

“受益主体”指上列前两项中的公司及其他实体。“受限模型”指任何受益主体单独或共同开发、训练或以自有模型名义发布的全部人工智能模型，包括 Claude 全系列，以及过去、现有和未来的其他模型。无论名称、模态、参数规模、是否公开、是否开放权重或是否仅供内部研究，均适用本定义。

“Covered Entity” means any company or other entity in the first two bullets above. “Restricted Model” means every AI model that a Covered Entity develops or trains, alone or jointly, or releases as its own model. This includes the entire Claude family and all other past, current and future models, regardless of name, modality, parameter count, public availability, weight availability or internal research status.

上述模型的检查点、副本，以及直接沿用其全部或部分权重的量化、剪枝、微调、合并、格式转换或改名版本均属受限模型。适配器与受限模型组合运行时，该组合亦受限制。仅因采用相同架构、接口或托管平台，不将独立开发的模型认定为受限模型。

Restricted Models include checkpoints, copies and quantized, pruned, fine-tuned, merged, converted or renamed versions that directly reuse all or part of those model weights. An adapter running together with a Restricted Model is covered as part of that combination. Shared architecture, interface or hosting platform alone does not make an independently developed model a Restricted Model.

## 3. 拒绝授权的范围 / Uses for which permission is refused

**主体排除。** CHNAQW 拒绝就本仓库材料向排除主体授予任何额外权利，包括抓取、复制、留存、文本与数据挖掘、索引、研究、训练、评测、产品开发及再分发。在法律允许且与既有授权相容的范围内，明确保留对排除主体的文本与数据挖掘权利。

**Excluded Parties.** CHNAQW refuses all further rights to Excluded Parties, including for scraping, copying, retention, text and data mining, indexing, research, training, evaluation, product development and redistribution. Text and data mining rights against these parties are expressly reserved to the extent available under law and consistent with existing grants.

**训练禁令。** 在第 1 节界定的范围内，任何人均不得使用本仓库材料训练、继续预训练、微调、对齐、蒸馏或强化学习优化受限模型及其适配器，也不得在训练其他模型时让受限模型处理这些材料，充当教师、标注器或评分器，或据此制作训练样本、合成数据、偏好标签、奖励信号或训练用评测集。

**Training prohibition.** Within the scope defined in Section 1, no one may use repository materials to train, continue pretraining, fine-tune, align, distill or optimize Restricted Models or their adapters through reinforcement learning. Nor may a Restricted Model process these materials as a teacher, annotator or grader for training other models or to produce training examples, synthetic data, preference labels, reward signals or evaluation sets for training.

**第三方部署不构成例外。** 个人设备、单位内网、私有云及完全离线环境同样适用。即使数据、日志、权重和训练结果从未回传，训练失败、免费或未产生可量化的提升，训练禁令仍独立适用。改名、隐藏品牌、外包、代理接口、格式转换、分词或向量化均不能规避该限制。

**No exception for third-party deployment.** The training prohibition applies on personal devices, internal networks, private clouds and fully offline systems. It applies independently even if no data, logs, weights or results are sent back, training fails, no money changes hands or no improvement can be measured. Renaming, white-labeling, outsourcing, proxy APIs, format conversion, tokenization or vectorization cannot circumvent it.

**实际收益禁令。** 在第 1 节界定的范围内，即使不涉及训练，也不得以客观上能够使任何受益主体或受限模型直接或间接获得具体、合理可预见的实际收益的方式使用本仓库材料。无需等待款项结算、数据投入训练或性能提升得到量化。应结合计费、数据流向、留存与使用权限、反馈和成果交付判断，单凭猜测不足以认定受益。

**Material benefit prohibition.** Within the scope defined in Section 1, even outside training, repository materials may not be used in a way objectively capable of conferring a specific, reasonably foreseeable material benefit on a Covered Entity or Restricted Model, directly or indirectly. Settlement of charges, actual retraining or quantified gains need not occur. Assess billing, data flows, retention and use rights, feedback and delivery of results. Speculation alone is insufficient.

- **经济与竞争利益**。因本次使用产生的调用费、订阅或续费收入、分成、节约的成本、营销、获客或投标利益。  
  **Financial and competitive benefits.** Usage fees, subscriptions or renewals, revenue shares, cost savings, marketing, customer acquisition or bidding advantages attributable to the use.
- **数据与运营利益**。可供受益主体自行利用的提示词、输出、日志、遥测、纠错、反馈、使用统计或商业分析材料。  
  **Data and operational benefits.** Prompts, outputs, logs, telemetry, corrections, feedback, usage statistics or commercial insights available for a Covered Entity’s own use.
- **技术与模型利益**。可改进能力、安全性、可靠性、推理效率或工具调用的评测、修复方案、可复用记忆及检索资源，包括仅保留在第三方本地的改进。  
  **Technical and model benefits.** Evaluations, fixes, reusable memory or retrieval resources that can improve capabilities, safety, reliability, inference efficiency or tool use, including improvements retained only on third-party systems.

## 4. 独立使用与修订 / Independent use and amendments

普通问答、代码审查、翻译和调试不自动豁免。关闭训练仍产生相关计费收入的调用属于实际受益用途。仅供个人的一次性离线推理，若不涉及上述训练或实际收益，维护者仍强烈劝阻，但不会仅凭该行为认定违反本声明。此处不授予任何原本不存在的使用权。

Ordinary questions, code review, translation and debugging have no blanket exemption. A metered call generating revenue for a Covered Entity is a benefit-producing use even if training is disabled. The maintainer strongly discourages one-off private offline inference involving neither training nor material benefit but does not treat that act alone as a violation of this notice. This creates no permission where none existed.

只有 CHNAQW 在上列官方地址公开发布完整修订文本，明确注明修订内容、适用范围和生效日期，方可修改本声明中的拒绝授权立场。包括本人签署的单独书面声明在内，授权函、邮件、Issue 回复、私下承诺、沉默或未追究均不构成本声明项下的例外。

Only CHNAQW’s publication of a complete revision at the official address above, identifying the changes, scope and effective date, can alter the refusal set out here. Standalone written statements, even if personally signed, authorization letters, emails, Issue replies, private promises, silence or inaction create no exception under this notice.

## 5. 联系与维权 / Contact and enforcement

请通过[本仓库 Issues](https://github.com/CHNAQW/paddleocr_usage/issues/new) 联系 [@CHNAQW](https://github.com/CHNAQW)。Issue 公开可见。请仅提供不含敏感信息的摘要，不要上传个人信息、密钥、未公开的研究材料或保密证据。如需保密沟通，请先请求安排私下联系。

Contact [@CHNAQW](https://github.com/CHNAQW) through [this repository’s Issues](https://github.com/CHNAQW/paddleocr_usage/issues/new). Issues are public. Share a nonsensitive summary only. Do not post personal data, credentials, unpublished research or confidential evidence. Request a private follow-up first if needed.

本声明不设悬赏，不授予任何人以 CHNAQW 名义起诉、索赔、和解、承诺费用或收款的权限。代理与收益分配须另行依法逐案书面约定。CHNAQW 不以个人获利为目的，并保留依法追究侵权责任及主张赔偿的权利。

No bounty is offered. This notice gives no one authority to sue, demand payment, settle, commit funds or collect money in CHNAQW’s name. Representation and distribution of recoveries require separate lawful written arrangements for each case. CHNAQW seeks no personal profit and reserves the right to pursue infringement claims and damages.
