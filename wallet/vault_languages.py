"""Offline interface translations. Never translate vault files or addresses."""
import re

LANGUAGES = [('en', 'English'), ('zh-CN', '简体中文'), ('es', 'Español'),
             ('ja', '日本語'), ('ko', '한국어'), ('th', 'ไทย')]

_ROWS = '''
SegWit PQSB  /  Bitcoin mainnet  /  Unreviewed software|SegWit PQSB  /  比特币主网  /  未经审查的软件|SegWit PQSB  /  Red principal Bitcoin  /  Software sin revisar|SegWit PQSB  /  ビットコイン・メインネット  /  未レビューのソフトウェア|SegWit PQSB  /  비트코인 메인넷  /  검토되지 않은 소프트웨어|SegWit PQSB  /  เครือข่ายหลักบิตคอยน์  /  ซอฟต์แวร์ที่ยังไม่ผ่านการตรวจสอบ
Install Espresso (online)|安装 Espresso（联网）|Instalar Espresso (en línea)|Espressoをインストール（オンライン）|Espresso 설치 (온라인)|ติดตั้ง Espresso (ออนไลน์)
Create vault (offline)|创建金库（离线）|Crear bóveda (sin conexión)|金庫を作成（オフライン）|금고 생성 (오프라인)|สร้างตู้นิรภัย (ออฟไลน์)
Create batch vaults (offline)|批量创建金库（离线）|Crear bóvedas por lote (sin conexión)|金庫を一括作成（オフライン）|금고 일괄 생성 (오프라인)|สร้างตู้นิรภัยเป็นชุด (ออฟไลน์)
Restore (offline)|恢复金库（离线）|Restaurar (sin conexión)|復元（オフライン）|복원 (오프라인)|กู้คืน (ออฟไลน์)
Offline ready|离线就绪|Listo para uso sin conexión|オフライン操作の準備完了|오프라인 사용 준비 완료|พร้อมใช้งานออฟไลน์
Install Espresso once, then disconnect.|请先联网安装 Espresso，然后断开网络。|Instala Espresso una vez y después desconéctate.|Espressoを一度インストールしてからネットを切断してください。|Espresso를 한 번 설치한 후 인터넷 연결을 끊으세요.|ติดตั้ง Espresso หนึ่งครั้ง จากนั้นตัดการเชื่อมต่ออินเทอร์เน็ต
Online setup|联网安装|Instalación en línea|オンライン設定|온라인 설치|ติดตั้งออนไลน์
Download EspressoSystems/PQSB from GitHub? No vault file is needed.|是否从 GitHub 下载 EspressoSystems/PQSB？无需提供金库文件。|¿Descargar EspressoSystems/PQSB desde GitHub? No se necesita ningún archivo de bóveda.|GitHubからEspressoSystems/PQSBをダウンロードしますか？金庫ファイルは不要です。|GitHub에서 EspressoSystems/PQSB를 다운로드할까요? 금고 파일은 필요하지 않습니다.|ดาวน์โหลด EspressoSystems/PQSB จาก GitHub หรือไม่? ไม่ต้องใช้ไฟล์ตู้นิรภัย
Downloading Espresso…|正在下载 Espresso…|Descargando Espresso…|Espressoをダウンロード中…|Espresso 다운로드 중…|กำลังดาวน์โหลด Espresso…
Disconnect from the network before opening or creating a vault.|打开或创建金库前，请先断开网络。|Desconéctate de la red antes de abrir o crear una bóveda.|金庫を開く、または作成する前にネットを切断してください。|금고를 열거나 만들기 전에 네트워크 연결을 끊으세요.|ตัดการเชื่อมต่อเครือข่ายก่อนเปิดหรือสร้างตู้นิรภัย
Offline|离线操作|Sin conexión|オフライン|오프라인|ออฟไลน์
Are you offline and using encrypted local storage? The JSON contains unencrypted secrets.|是否已断网并使用加密的本地存储？JSON 文件包含未加密的秘密信息。|¿Estás sin conexión y usas almacenamiento local cifrado? El JSON contiene secretos sin cifrar.|ネットを切断し、暗号化されたローカルストレージを使用していますか？JSONには暗号化されていない秘密情報が含まれます。|인터넷 연결을 끊고 암호화된 로컬 저장소를 사용 중인가요? JSON에는 암호화되지 않은 비밀 정보가 포함됩니다.|คุณออฟไลน์และใช้ที่เก็บข้อมูลในเครื่องที่เข้ารหัสหรือไม่? JSON มีข้อมูลลับที่ไม่ได้เข้ารหัส
Copy the JSON to a second encrypted drive. Open that copy with Restore.|请将 JSON 复制到第二块加密磁盘，再用“恢复金库”打开该副本。|Copia el JSON a otra unidad cifrada. Abre esa copia con Restaurar.|JSONを2つ目の暗号化ドライブにコピーし、そのコピーを「復元」で開いてください。|JSON을 두 번째 암호화 드라이브에 복사한 후 복원으로 해당 사본을 여세요.|คัดลอก JSON ไปยังไดรฟ์เข้ารหัสอีกตัว แล้วเปิดสำเนานั้นด้วยการกู้คืน
Not a matching second copy.|不是匹配的第二份副本。|No es una segunda copia coincidente.|一致する2つ目のコピーではありません。|일치하는 두 번째 사본이 아닙니다.|ไม่ใช่สำเนาที่สองที่ตรงกัน
Second copy matches. Do not fund this address yet.|第二份副本匹配。暂时不要向此地址转账。|La segunda copia coincide. No envíes fondos todavía.|2つ目のコピーが一致しました。まだこのアドレスに送金しないでください。|두 번째 사본이 일치합니다. 아직 이 주소로 입금하지 마세요.|สำเนาที่สองตรงกัน ยังไม่ควรโอนเงินไปยังที่อยู่นี้
Restored. Compare the entire address with your original. Never reuse a vault.|恢复成功。请与原地址逐字核对完整地址。切勿重复使用金库。|Restaurado. Compara la dirección completa con la original. Nunca reutilices una bóveda.|復元しました。元のアドレスと全体を照合してください。金庫は再利用しないでください。|복원되었습니다. 전체 주소를 원본과 비교하세요. 금고를 재사용하지 마세요.|กู้คืนแล้ว เปรียบเทียบที่อยู่ทั้งหมดกับต้นฉบับ ห้ามใช้ตู้นิรภัยซ้ำ
Setup required|需要完成安装|Instalación necesaria|設定が必要です|설치 필요|ต้องติดตั้งก่อน
Vault operation failed|金库操作失败|Error en la operación de bóveda|金庫操作に失敗|금고 작업 실패|การทำงานของตู้นิรภัยล้มเหลว
Offline batch|离线批量创建|Lote sin conexión|オフライン一括作成|오프라인 일괄 생성|สร้างเป็นชุดแบบออฟไลน์
Disconnect from the internet and choose encrypted storage. Each vault file contains independent secrets. Keep every secret file offline.|请断开网络并选择加密存储。每个金库文件包含独立的秘密信息。请将所有秘密文件离线保存。|Desconecta internet y elige almacenamiento cifrado. Cada archivo contiene secretos independientes. Guarda todos los archivos secretos sin conexión.|ネットを切断し、暗号化ストレージを選んでください。各金庫ファイルには独立した秘密情報が含まれます。すべてオフラインで保管してください。|인터넷 연결을 끊고 암호화된 저장소를 선택하세요. 각 금고에는 독립적인 비밀 정보가 있습니다. 모든 비밀 파일을 오프라인으로 보관하세요.|ตัดการเชื่อมต่ออินเทอร์เน็ตและเลือกที่เก็บข้อมูลที่เข้ารหัส แต่ละไฟล์มีข้อมูลลับแยกกัน เก็บไฟล์ลับทั้งหมดแบบออฟไลน์
Batch vaults|批量金库|Bóvedas por lote|金庫の一括作成|일괄 금고|ตู้นิรภัยเป็นชุด
How many independent vaults?|创建多少个独立金库？|¿Cuántas bóvedas independientes?|独立した金庫をいくつ作成しますか？|독립적인 금고를 몇 개 만들까요?|ต้องการสร้างตู้นิรภัยอิสระกี่แห่ง?
Choose encrypted storage for the batch|为此批金库选择加密存储位置|Elige almacenamiento cifrado para el lote|一括作成先の暗号化ストレージを選択|일괄 생성할 암호화 저장소 선택|เลือกที่เก็บข้อมูลที่เข้ารหัสสำหรับชุดนี้
Could not create a new batch folder.|无法创建新的批量金库文件夹。|No se pudo crear la carpeta del lote.|新しい一括作成フォルダーを作成できません。|새 일괄 폴더를 만들 수 없습니다.|สร้างโฟลเดอร์ชุดใหม่ไม่ได้
Creating independent one-time vaults…|正在创建独立的一次性金库…|Creando bóvedas independientes de un solo uso…|独立した一度限りの金庫を作成中…|독립적인 일회용 금고 생성 중…|กำลังสร้างตู้นิรภัยอิสระแบบใช้ครั้งเดียว…
Created {done} of {count} independent vaults.|已创建 {done} / {count} 个独立金库。|Creadas {done} de {count} bóvedas independientes.|{count}個中{done}個の金庫を作成しました。|독립 금고 {count}개 중 {done}개 생성됨.|สร้างตู้นิรภัยแล้ว {done} จาก {count} แห่ง
Created {count} vaults. Back up and restore-check every secret file offline. Import only public-addresses.json into SegQ.|已创建 {count} 个金库。请离线备份并逐一恢复验证秘密文件。仅将 public-addresses.json 导入 SegQ。|Creadas {count} bóvedas. Haz copias y verifica cada archivo secreto restaurándolo sin conexión. Importa solo public-addresses.json en SegQ.|金庫を{count}個作成しました。各秘密ファイルをオフラインでバックアップし、復元を検証してください。SegQにはpublic-addresses.jsonのみ読み込んでください。|금고 {count}개를 생성했습니다. 모든 비밀 파일을 오프라인에서 백업하고 복원 검증하세요. SegQ에는 public-addresses.json만 가져오세요.|สร้าง {count} แห่งแล้ว สำรองและทดสอบกู้คืนทุกไฟล์ลับแบบออฟไลน์ นำเข้าเฉพาะ public-addresses.json ใน SegQ
Batch stopped.|批量创建已停止。|Lote detenido.|一括作成を停止しました。|일괄 생성이 중지되었습니다.|หยุดการสร้างเป็นชุดแล้ว
File already exists. Choose a NEW filename; keep the existing vault.|文件已存在。请选择新文件名，保留已有金库。|El archivo ya existe. Elige un nombre NUEVO y conserva la bóveda existente.|ファイルが既に存在します。新しいファイル名を選び、既存の金庫を保管してください。|파일이 이미 있습니다. 새 파일명을 선택하고 기존 금고를 보관하세요.|มีไฟล์อยู่แล้ว เลือกชื่อไฟล์ใหม่และเก็บตู้นิรภัยเดิมไว้
Required program or folder missing. Install Python and Git, then run Install Espresso online.|缺少必要程序或文件夹。请安装 Python 和 Git，再联网运行“安装 Espresso”。|Falta un programa o carpeta. Instala Python y Git y ejecuta Instalar Espresso en línea.|必要なプログラムまたはフォルダーがありません。PythonとGitをインストールし、オンラインでEspressoをインストールしてください。|필수 프로그램이나 폴더가 없습니다. Python과 Git을 설치한 후 온라인에서 Espresso 설치를 실행하세요.|ไม่พบโปรแกรมหรือโฟลเดอร์ที่จำเป็น ติดตั้ง Python และ Git แล้วติดตั้ง Espresso ขณะออนไลน์
Access denied. Choose a writable folder on your encrypted drive.|访问被拒绝。请选择加密磁盘上可写入的文件夹。|Acceso denegado. Elige una carpeta con permiso de escritura en tu unidad cifrada.|アクセスが拒否されました。暗号化ドライブ上の書き込み可能なフォルダーを選んでください。|접근이 거부되었습니다. 암호화된 드라이브의 쓰기 가능한 폴더를 선택하세요.|ถูกปฏิเสธการเข้าถึง เลือกโฟลเดอร์ที่เขียนได้บนไดรฟ์เข้ารหัส
Missing Python module: {module}. Setup is incomplete.|缺少 Python 模块：{module}。安装尚未完成。|Falta el módulo Python: {module}. Instalación incompleta.|Pythonモジュールがありません：{module}。設定が未完了です。|Python 모듈 누락: {module}. 설치가 완료되지 않았습니다.|ไม่พบโมดูล Python: {module} การติดตั้งยังไม่สมบูรณ์
Vault validation failed: existing filename, wrong Espresso revision, modified source, or incompatible vault file. Keep the original file.|金库校验失败：可能是文件名已存在、Espresso 版本不符、源码被修改或金库文件不兼容。请保留原文件。|Validación fallida: nombre existente, revisión incorrecta de Espresso, código modificado o archivo incompatible. Conserva el original.|金庫の検証に失敗しました。既存のファイル名、Espressoの版の不一致、ソースの変更、非対応の金庫ファイルが考えられます。元のファイルを保管してください。|금고 검증 실패: 기존 파일명, 잘못된 Espresso 버전, 수정된 소스 또는 호환되지 않는 파일일 수 있습니다. 원본을 보관하세요.|ตรวจสอบตู้นิรภัยไม่ผ่าน อาจมีชื่อไฟล์ซ้ำ เวอร์ชัน Espresso ไม่ตรง ซอร์สถูกแก้ไข หรือไฟล์ไม่รองรับ เก็บไฟล์ต้นฉบับไว้
Cannot reach GitHub. Check your connection and DNS, then retry Install Espresso online.|无法连接 GitHub。请检查网络和 DNS，再联网重试“安装 Espresso”。|No se puede conectar con GitHub. Comprueba la conexión y el DNS y reintenta la instalación.|GitHubに接続できません。接続とDNSを確認し、オンラインで再インストールしてください。|GitHub에 연결할 수 없습니다. 인터넷과 DNS를 확인하고 Espresso 설치를 다시 시도하세요.|เชื่อมต่อ GitHub ไม่ได้ ตรวจสอบอินเทอร์เน็ตและ DNS แล้วลองติดตั้ง Espresso อีกครั้ง
The installed Espresso command does not match this toolkit. Re-run Install Espresso online.|已安装的 Espresso 命令与工具包不兼容。请联网重新运行“安装 Espresso”。|El comando de Espresso no coincide con el kit. Ejecuta de nuevo la instalación en línea.|Espressoのコマンドがこのキットと一致しません。オンラインで再インストールしてください。|설치된 Espresso 명령이 도구와 맞지 않습니다. 온라인에서 다시 설치하세요.|คำสั่ง Espresso ไม่ตรงกับชุดเครื่องมือ กรุณาติดตั้ง Espresso ออนไลน์อีกครั้ง
Helper command failed (exit {code}). Keep existing files. Check Python, Git and Espresso setup.|辅助命令失败（退出码 {code}）。请保留已有文件，并检查 Python、Git 和 Espresso 的安装。|Falló el comando auxiliar (código {code}). Conserva los archivos y comprueba Python, Git y Espresso.|補助コマンドに失敗（終了コード{code}）。既存ファイルを保管し、Python・Git・Espressoの設定を確認してください。|보조 명령 실패 (종료 코드 {code}). 기존 파일을 보관하고 Python, Git, Espresso 설치를 확인하세요.|คำสั่งเสริมล้มเหลว (รหัส {code}) เก็บไฟล์เดิมไว้ แล้วตรวจสอบ Python, Git และ Espresso
Operation failed ({kind}). Keep your existing vault files.|操作失败（{kind}）。请保留已有金库文件。|La operación falló ({kind}). Conserva tus archivos de bóveda.|操作に失敗（{kind}）。既存の金庫ファイルを保管してください。|작업 실패 ({kind}). 기존 금고 파일을 보관하세요.|การทำงานล้มเหลว ({kind}) เก็บไฟล์ตู้นิรภัยเดิมไว้
Save a NEW private vault file|保存新的私密金库文件|Guardar un NUEVO archivo privado de bóveda|新しい秘密金庫ファイルを保存|새 비공개 금고 파일 저장|บันทึกไฟล์ตู้นิรภัยส่วนตัวใหม่
Open a private vault backup|打开私密金库备份|Abrir copia privada de bóveda|秘密金庫のバックアップを開く|비공개 금고 백업 열기|เปิดไฟล์สำรองตู้นิรภัยส่วนตัว
JSON files|JSON 文件|Archivos JSON|JSONファイル|JSON 파일|ไฟล์ JSON
All files|所有文件|Todos los archivos|すべてのファイル|모든 파일|ไฟล์ทั้งหมด
'''.strip().splitlines()

ROWS = [row.split('|') for row in _ROWS]
assert all(len(row) == len(LANGUAGES) for row in ROWS)
DICTIONARIES = {code: {row[0]: row[index] for row in ROWS}
                for index, (code, _) in enumerate(LANGUAGES)}
_TEMPLATES = []
for row in ROWS:
    names = re.findall(r'\{(\w+)\}', row[0])
    if names:
        pattern = re.escape(row[0])
        for name in names:
            pattern = pattern.replace(re.escape('{'+name+'}'), '(?P<'+name+'>[^\n]+?)')
        _TEMPLATES.append((re.compile('^'+pattern+'$'), row[0]))

def translate(text, language='en'):
    table = DICTIONARIES.get(language, DICTIONARIES['en'])
    if text in table:
        return table[text]
    for pattern, key in _TEMPLATES:
        match = pattern.fullmatch(text)
        if match:
            return table[key].format(**match.groupdict())
    prefix = 'Batch stopped. '
    if text.startswith(prefix):
        return table['Batch stopped.']+' '+translate(text[len(prefix):], language)
    return text
