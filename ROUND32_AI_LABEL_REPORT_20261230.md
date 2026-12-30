# Round32 AI 独立标注报告（2026-12-30）

方法：读 validation/p8_label_pack.json（SHA256
789ef2f51a330a2bd21422a594430d85315c0b045a77f3023309184a99bb92d9，
pack_anchor f7ffa96d 系）每样本自身 30 根 1m OHLC，用
regime/recognition.py classify_window 输出 AI_LABEL+中文理由+
置信度+特征+逐类分数。不确定/弱证据/冲突 -> UNKNOWN。
未读未来价格/收益/模型预测；human_label 全 null 未用作输入。
引擎参数先于标注冻结披露，未用这 100 样本调参。

分布（100）：UPTREND 9、DOWNTREND 8、RANGE 21、RALLY_FADE 21、
DIP_REBOUND 14、UNKNOWN 27。UNKNOWN 最高=证据门槛偏严或样本
多为过渡形态，如实保留不强行分类。

工件（experiments/round32_regime/，SHA 见结果 JSON 与提交）：
- ai_labels_100.json（c790529d…）/ ai_labels_100.csv（f7cece6f…）
  独立文件，含 sample_id/anchor/源文件/窗口/AI_LABEL/置信度/
  理由/特征/分数，HUMAN_LABEL 恒 null。
- chatgpt_batch_1..5_of_5.txt：供 frank 转发 ChatGPT 的盲标包，
  每批 20 条、只含 UID+30 根 OHLC+六类定义，**不含 AI_LABEL**
  防锚定；chatgpt_batch_index.json 保留完整 UID->批次映射。
  尚未获得 ChatGPT 结果，不声称已获。

红线明示：AI_LABEL 不是人工真值；原 pack/pack_anchor/模板 CSV/
HUMAN_LABEL 未改，P8 仍 BLOCKED_HUMAN 0/100；AI_LABEL 不得
同批训练后宣称独立验证；与未来人工/ChatGPT 标注对照只算
一致率研究。NOT DEPLOYABLE。
