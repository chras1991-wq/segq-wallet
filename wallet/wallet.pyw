"""SegQ Wallet desktop preview. PQSB secrets stay in user-selected offline files."""
import importlib.util
import json
import os
from pathlib import Path
import queue
import subprocess
import sys
import threading
import time
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
import webbrowser

HOME=Path(__file__).resolve().parent
DATA=Path(os.environ.get('LOCALAPPDATA',str(Path.home()/'.local/share')))/'SegQ'/'VaultKit'
def module(name):
    spec=importlib.util.spec_from_file_location(name,HOME/(name+'.py'))
    result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result);return result
core=module('wallet_core')
locales=module('vault_languages')

WORDS='''
Overview|总览|Resumen|概要|개요|ภาพรวม
Assets|资产|Activos|資産|자산|สินทรัพย์
Vaults|金库|Bóvedas|金庫|금고|ตู้นิรภัย
Activity|活动|Actividad|履歴|활동|กิจกรรม
Settings|设置|Ajustes|設定|설정|ตั้งค่า
Your assets. Your control.|你的资产，由你掌控。|Tus activos. Tu control.|資産の管理は、あなたの手で。|내 자산은 내가 관리합니다.|สินทรัพย์ของคุณ คุณควบคุมเอง
Bitcoin mainnet|比特币主网|Red principal Bitcoin|ビットコイン・メインネット|비트코인 메인넷|เครือข่ายหลักบิตคอยน์
Offline|离线|Sin conexión|オフライン|오프라인|ออฟไลน์
Online session|在线会话|Sesión en línea|オンラインセッション|온라인 세션|เซสชันออนไลน์
Sync|同步|Sincronizar|同期|동기화|ซิงค์
Confirmed balance|已确认余额|Saldo confirmado|承認済み残高|확인된 잔액|ยอดคงเหลือที่ยืนยันแล้ว
Pending change|待确认变动|Cambio pendiente|未承認の変動|미확인 변동|ยอดเปลี่ยนแปลงที่รอยืนยัน
No balance fetched|尚未获取余额|Saldo no consultado|残高は未取得|잔액을 아직 조회하지 않음|ยังไม่ได้ดึงยอดคงเหลือ
Your SegQ collection|你的 SegQ 藏品|Tu colección SegQ|あなたのSegQコレクション|내 SegQ 컬렉션|คอลเลกชัน SegQ ของคุณ
Owned inscriptions|持有的铭文|Inscripciones en posesión|保有インスクリプション|보유 인스크립션|อินสคริปชันที่ถือครอง
Create a vault|创建金库|Crear bóveda|金庫を作成|금고 생성|สร้างตู้นิรภัย
Restore a vault|恢复金库|Restaurar bóveda|金庫を復元|금고 복원|กู้คืนตู้นิรภัย
Watch an address|观察地址|Observar dirección|アドレスを監視|주소 관찰|ติดตามที่อยู่
Receive|接收|Recibir|受取|받기|รับ
Copy address|复制地址|Copiar dirección|アドレスをコピー|주소 복사|คัดลอกที่อยู่
Address copied|地址已复制|Dirección copiada|アドレスをコピーしました|주소를 복사했습니다|คัดลอกที่อยู่แล้ว
View artwork|查看作品|Ver obra|作品を見る|작품 보기|ดูผลงาน
No SegQ inscriptions found|未发现 SegQ 铭文|No se encontraron inscripciones SegQ|SegQインスクリプションはありません|SegQ 인스크립션이 없습니다|ไม่พบอินสคริปชัน SegQ
Add your first vault|添加第一个金库|Añade tu primera bóveda|最初の金庫を追加|첫 금고 추가|เพิ่มตู้นิรภัยแรก
No transactions fetched|尚未获取交易|Transacciones no consultadas|取引履歴は未取得|거래를 아직 조회하지 않음|ยังไม่ได้ดึงธุรกรรม
Confirmed|已确认|Confirmada|承認済み|확인됨|ยืนยันแล้ว
Pending|待确认|Pendiente|未承認|미확인|รอยืนยัน
Watch only|仅观察|Solo observación|監視のみ|관찰 전용|ติดตามเท่านั้น
PQSB checked this session|本次会话已校验 PQSB|PQSB verificado en esta sesión|このセッションでPQSB検証済み|이번 세션에서 PQSB 검증됨|ตรวจสอบ PQSB ในเซสชันนี้แล้ว
Indexer-reported holdings|索引器报告的持有资产|Posesiones informadas por el indexador|インデクサーによる保有情報|인덱서 보고 보유 자산|การถือครองตามข้อมูลดัชนี
Ownership not checked|尚未检查持有情况|Posesión no comprobada|保有状況は未確認|보유 상태 미확인|ยังไม่ได้ตรวจสอบการถือครอง
Install PQSB engine|安装 PQSB 引擎|Instalar motor PQSB|PQSBエンジンをインストール|PQSB 엔진 설치|ติดตั้งเอนจิน PQSB
Verify PQSB engine|校验 PQSB 引擎|Verificar motor PQSB|PQSBエンジンを検証|PQSB 엔진 검증|ตรวจสอบเอนจิน PQSB
Bundled PQSB engine verified|内置 PQSB 引擎校验通过|Motor PQSB incluido verificado|内蔵PQSBエンジンの検証完了|내장 PQSB 엔진 검증 완료|ตรวจสอบเอนจิน PQSB ในตัวแล้ว
Local ord indexer|本地 ord 索引器|Indexador ord local|ローカルordインデクサー|로컬 ord 인덱서|ดัชนี ord ในเครื่อง
Save settings|保存设置|Guardar ajustes|設定を保存|설정 저장|บันทึกการตั้งค่า
Settings saved|设置已保存|Ajustes guardados|設定を保存しました|설정 저장됨|บันทึกการตั้งค่าแล้ว
Go offline|切换离线|Desconectarse|オフラインにする|오프라인 전환|เปลี่ยนเป็นออฟไลน์
Public address|公开地址|Dirección pública|公開アドレス|공개 주소|ที่อยู่สาธารณะ
Vault name|金库名称|Nombre de bóveda|金庫名|금고 이름|ชื่อตู้นิรภัย
New vault|新金库|Nueva bóveda|新しい金庫|새 금고|ตู้นิรภัยใหม่
Working…|处理中…|Procesando…|処理中…|처리 중…|กำลังดำเนินการ…
Sync complete|同步完成|Sincronización completa|同期完了|동기화 완료|ซิงค์เสร็จแล้ว
Sync incomplete|同步未完成|Sincronización incompleta|同期は未完了|동기화 미완료|ซิงค์ไม่สมบูรณ์
No successful sync yet|尚无成功同步|Sin sincronizaciones correctas|同期はまだ成功していません|아직 동기화 성공 기록 없음|ยังซิงค์ไม่สำเร็จ
Privacy and security|隐私与安全|Privacidad y seguridad|プライバシーと安全性|개인정보 및 보안|ความเป็นส่วนตัวและความปลอดภัย
Research preview|研究预览版|Versión de investigación|研究プレビュー|연구 미리보기|รุ่นตัวอย่างงานวิจัย
No independent security audit. Mainnet spending is not enabled in this preview.|尚未进行独立安全审计，此预览版未开放主网支出。|Sin auditoría independiente. El envío en mainnet no está habilitado en esta versión.|独立した安全性監査は未実施です。このプレビューではメインネット送金は無効です。|독립 보안 감사를 받지 않았습니다. 이 미리보기에서는 메인넷 송금을 지원하지 않습니다.|ยังไม่มีการตรวจสอบความปลอดภัยอิสระ รุ่นนี้ยังไม่เปิดการส่งบนเครือข่ายหลัก
An address alone does not prove PQSB protection. Restore its private backup offline to check the script locally.|地址本身不能证明 PQSB 保护。请离线恢复私密备份，在本地校验脚本。|Una dirección no prueba protección PQSB. Restaura la copia privada sin conexión para verificar el script.|アドレスだけではPQSB保護を証明できません。秘密バックアップをオフラインで復元しスクリプトを確認してください。|주소만으로 PQSB 보호를 증명할 수 없습니다. 비공개 백업을 오프라인에서 복원해 스크립트를 검증하세요.|ที่อยู่เพียงอย่างเดียวพิสูจน์ PQSB ไม่ได้ กู้คืนไฟล์ลับแบบออฟไลน์เพื่อตรวจสอบสคริปต์
This wallet stores public addresses only. Vault backups remain in the files you choose. Never upload them.|钱包只保存公开地址，金库备份保留在你选择的文件中，切勿上传。|La cartera guarda solo direcciones públicas. Las copias privadas quedan donde tú elijas. Nunca las subas.|ウォレットには公開アドレスのみ保存します。金庫のバックアップは選択したファイルで保管し、アップロードしないでください。|지갑에는 공개 주소만 저장합니다. 금고 백업은 선택한 파일에 보관하며 업로드하지 마세요.|กระเป๋าบันทึกเฉพาะที่อยู่สาธารณะ ไฟล์สำรองตู้นิรภัยอยู่ในตำแหน่งที่คุณเลือก ห้ามอัปโหลด
Sync sends public addresses to mempool.space and your selected ord indexer. Continue?|同步会将公开地址发送给 mempool.space 和你选择的 ord 索引器。是否继续？|La sincronización envía direcciones públicas a mempool.space y al indexador ord elegido. ¿Continuar?|同期では公開アドレスをmempool.spaceと選択したordに送信します。続行しますか？|동기화 시 공개 주소를 mempool.space와 선택한 ord 인덱서로 전송합니다. 계속할까요?|การซิงค์ส่งที่อยู่สาธารณะไปยัง mempool.space และดัชนี ord ที่เลือก ดำเนินการต่อหรือไม่?
Disconnect from the internet before creating or restoring a private vault. Continue only when offline and using encrypted storage.|创建或恢复私密金库前请断网。确认已离线并使用加密存储后再继续。|Desconecta internet antes de crear o restaurar una bóveda privada. Continúa solo sin conexión y con almacenamiento cifrado.|秘密金庫の作成・復元前にネットを切断してください。オフラインで暗号化ストレージを使用している場合のみ続行してください。|비공개 금고 생성 또는 복원 전에 인터넷을 끊으세요. 오프라인 상태에서 암호화 저장소를 사용할 때만 계속하세요.|ตัดอินเทอร์เน็ตก่อนสร้างหรือกู้คืนตู้นิรภัยส่วนตัว ดำเนินการต่อเมื่อออฟไลน์และใช้ที่เก็บข้อมูลเข้ารหัสเท่านั้น
Back up the private JSON to a second encrypted drive. Restore that second copy and compare the full address before any deposit.|请将私密 JSON 备份到第二块加密磁盘，恢复第二份副本并核对完整地址后，再考虑存入资金。|Copia el JSON privado a otra unidad cifrada. Restaura esa copia y compara toda la dirección antes de depositar.|秘密JSONを別の暗号化ドライブにコピーし、2つ目のコピーを復元して全アドレスを照合してから入金してください。|비공개 JSON을 두 번째 암호화 드라이브에 백업하고 사본을 복원해 전체 주소를 비교한 후 입금하세요.|สำรอง JSON ส่วนตัวไปยังไดรฟ์เข้ารหัสอีกตัว กู้คืนสำเนานั้นและเปรียบเทียบที่อยู่ทั้งหมดก่อนฝาก
Configure an ord server with address indexing enabled (--index-addresses). Network reads start only when you press Sync.|请配置启用 --index-addresses 的 ord 服务。只有点击“同步”才会发起网络读取。|Configura ord con --index-addresses. Las consultas solo empiezan al pulsar Sincronizar.|ordを--index-addresses付きで設定してください。「同期」を押した場合のみ通信します。|ord 서버에서 --index-addresses를 활성화하세요. 동기화를 누를 때만 네트워크 조회를 시작합니다.|ตั้งค่า ord ด้วย --index-addresses การอ่านเครือข่ายเริ่มเมื่อกดซิงค์เท่านั้น
Unissued editions and presale reservations are not owned inscriptions.|尚未发行的版本和预售预留不属于已持有的铭文。|Las ediciones no emitidas y las reservas no son inscripciones en posesión.|未発行エディションや予約は、保有インスクリプションではありません。|미발행 에디션과 사전 판매 예약은 보유 인스크립션이 아닙니다.|เอดิชันที่ยังไม่ออกและการจองพรีเซลไม่ใช่อินสคริปชันที่ถือครอง
Receive address|接收地址|Dirección de recepción|受取アドレス|수신 주소|ที่อยู่รับ
Use a fresh, restore-checked one-time vault for each inscription. Watch-only addresses have no PQSB verification.|每个铭文使用新的、经过恢复校验的一次性金库。观察地址未验证 PQSB。|Usa una bóveda nueva de un solo uso, verificada por restauración, por inscripción. Las direcciones observadas no verifican PQSB.|各インスクリプションには復元検証済みの新しい一度限りの金庫を使用してください。監視アドレスはPQSB未検証です。|인스크립션마다 복원 검증된 새 일회용 금고를 사용하세요. 관찰 전용 주소는 PQSB를 검증하지 않습니다.|ใช้งานตู้นิรภัยใหม่แบบครั้งเดียวที่ทดสอบกู้คืนแล้วต่อหนึ่งอินสคริปชัน ที่อยู่ติดตามยังไม่ผ่านการตรวจสอบ PQSB
Sync failed. Check your network and indexer settings. Previous values are retained as stale.|同步失败，请检查网络和索引器设置。之前的数据保留为过期数据。|Error de sincronización. Revisa red e indexador. Los datos anteriores se conservan como desactualizados.|同期に失敗しました。ネットワークとインデクサー設定を確認してください。以前の値は古いデータとして保持します。|동기화 실패. 네트워크와 인덱서를 확인하세요. 이전 값은 오래된 데이터로 유지합니다.|ซิงค์ล้มเหลว ตรวจสอบเครือข่ายและดัชนี ค่าเดิมถูกเก็บไว้เป็นข้อมูลเก่า
Fresh data only after Sync. Offline values are cached and may be outdated.|仅同步后才有最新数据。离线缓存可能已经过期。|Datos actualizados solo tras sincronizar. Los valores sin conexión pueden estar desactualizados.|最新データは同期後に取得します。オフラインのキャッシュは古い可能性があります。|동기화 후에만 최신 데이터를 확인할 수 있습니다. 오프라인 캐시는 오래된 값일 수 있습니다.|ข้อมูลใหม่หลังซิงค์เท่านั้น ข้อมูลแคชออฟไลน์อาจล้าสมัย
'''
TABLE={code:{parts[0]:parts[index] for parts in (line.split('|') for line in WORDS.strip().splitlines())}
       for index,(code,_) in enumerate(locales.LANGUAGES)}

class Wallet:
    def __init__(self,root,path=None):
        self.root=root;root.title('SegQ Wallet · Research preview');root.configure(bg='white')
        root.geometry('1120x800');root.minsize(930,650)
        self.locale='en';self.page='Overview';self.online=False;self.busy=False;self.verified=set();self.cache={};self.updated=None
        self.messages=queue.Queue();self.notice='';self.generation=0
        self.data=Path(path).parent if path else DATA
        self.store=core.PublicStore(path or self.data/'wallet-public.json')
        try:
            saved=json.loads((self.data/'wallet-ui.json').read_text(encoding='utf-8')).get('language')
            if saved in TABLE:self.locale=saved
        except (OSError,ValueError,AttributeError):pass
        self.font=('Segoe UI',11);self.muted='#737780';self.line='#eceef0'
        style=ttk.Style();style.theme_use('clam')
        style.configure('TCombobox',fieldbackground='white',background='white',bordercolor=self.line,padding=7)
        self.shell=tk.Frame(root,bg='white');self.shell.pack(fill='both',expand=True)
        self.shell.columnconfigure(1,weight=1);self.shell.rowconfigure(0,weight=1)
        self.sidebar=tk.Frame(self.shell,bg='white',width=194,padx=22,pady=28);self.sidebar.grid(row=0,column=0,sticky='nsew');self.sidebar.grid_propagate(False)
        tk.Frame(self.shell,bg=self.line,width=1).grid(row=0,column=0,sticky='nse')
        self.main=tk.Frame(self.shell,bg='white');self.main.grid(row=0,column=1,sticky='nsew')
        self.render();root.after(100,self.poll)
    def t(self,text):return TABLE[self.locale].get(text,locales.translate(text,self.locale))
    def text(self,parent,text,size=11,color=None,bold=False,wrap=720):
        label=tk.Label(parent,text=self.t(text),font=('Segoe UI',size,'bold' if bold else 'normal'),fg=color or '#15171a',bg='white',anchor='w',justify='left',wraplength=wrap)
        label.pack(anchor='w',fill='x',pady=(0,8));return label
    def button(self,parent,label,command,primary=False):
        button=tk.Button(parent,text=self.t(label),command=command,font=self.font,bg='#191b1e' if primary else 'white',fg='white' if primary else '#1d2025',activebackground='#f2f3f5',activeforeground='#111111',relief='flat',bd=0,highlightthickness=1,highlightbackground=self.line,padx=15,pady=10,cursor='hand2',state='disabled' if self.busy else 'normal')
        button.pack(side='left',padx=(0,9),pady=4);return button
    def card(self,parent):
        frame=tk.Frame(parent,bg='white',highlightbackground=self.line,highlightthickness=1,padx=24,pady=22);frame.pack(fill='x',pady=(0,18));return frame
    def render(self):
        for frame in [self.sidebar,self.main]:
            for child in frame.winfo_children():child.destroy()
        self.text(self.sidebar,'SegQ',26,bold=True);self.text(self.sidebar,'W A L L E T',9,self.muted)
        tk.Frame(self.sidebar,bg='white',height=36).pack()
        for name in ['Overview','Assets','Vaults','Activity','Settings']:
            button=tk.Button(self.sidebar,text=self.t(name),anchor='w',font=('Segoe UI',12,'bold' if self.page==name else 'normal'),bg='#f5f6f7' if self.page==name else 'white',fg='#141619' if self.page==name else self.muted,relief='flat',bd=0,padx=12,pady=13,cursor='hand2',command=lambda key=name:self.navigate(key))
            button.pack(fill='x',pady=3)
        footer=tk.Frame(self.sidebar,bg='white');footer.pack(side='bottom',fill='x')
        self.text(footer,'Research preview',9,self.muted,wrap=145);self.text(footer,'Bitcoin mainnet',9,self.muted,wrap=145)
        top=tk.Frame(self.main,bg='white',padx=32,pady=22);top.pack(fill='x')
        language=ttk.Combobox(top,values=[name for _,name in locales.LANGUAGES],state='readonly',width=13);language.set(dict(locales.LANGUAGES)[self.locale]);language.pack(side='right')
        language.bind('<<ComboboxSelected>>',lambda event:self.set_language(language.get()))
        tk.Label(top,text='●  '+self.t('Online session' if self.online else 'Offline'),bg='white',fg=self.muted,font=('Segoe UI',10)).pack(side='left')
        tk.Frame(self.main,height=1,bg=self.line).pack(fill='x')
        canvas=tk.Canvas(self.main,bg='white',highlightthickness=0);scroll=ttk.Scrollbar(self.main,orient='vertical',command=canvas.yview);canvas.configure(yscrollcommand=scroll.set)
        scroll.pack(side='right',fill='y');canvas.pack(side='left',fill='both',expand=True)
        body=tk.Frame(canvas,bg='white',padx=32,pady=28);window=canvas.create_window((0,0),window=body,anchor='nw')
        body.bind('<Configure>',lambda event:canvas.configure(scrollregion=canvas.bbox('all')))
        canvas.bind('<Configure>',lambda event:canvas.itemconfigure(window,width=event.width))
        self.text(body,self.page,29,bold=True)
        getattr(self,'page_'+self.page.lower())(body)
        if self.notice:self.text(body,self.notice,10,self.muted)
    def navigate(self,page):self.page=page;self.render()
    def set_language(self,name):
        self.locale=next(code for code,label in locales.LANGUAGES if label==name)
        try:
            self.data.mkdir(parents=True,exist_ok=True)
            (self.data/'wallet-ui.json').write_text(json.dumps({'language':self.locale}),encoding='utf-8')
        except OSError:pass
        self.render()
    def actions(self,parent):
        row=tk.Frame(parent,bg='white');row.pack(anchor='w',pady=(4,20))
        self.button(row,'Create a vault',lambda:self.vault(True),True);self.button(row,'Restore a vault',lambda:self.vault(False));self.button(row,'Watch an address',self.watch)
    def page_overview(self,body):
        self.text(body,'Your assets. Your control.',12,self.muted)
        box=self.card(body);self.text(box,'Confirmed balance',11,self.muted)
        accounts=self.store.accounts
        complete=bool(accounts) and all(account['address'] in self.cache for account in accounts)
        amount=sum(self.cache[a['address']]['balance']['confirmed'] for a in accounts) if complete else None
        self.text(box,(f'{amount/100000000:.8f} BTC' if amount is not None else '— BTC'),35,bold=True)
        if complete:
            pending=sum(self.cache[a['address']]['balance']['pending'] for a in accounts)
            self.text(box,self.t('Pending change')+f'   {pending:+,} sats',11,self.muted)
        else:self.text(box,'No balance fetched',11,self.muted)
        row=tk.Frame(box,bg='white');row.pack(anchor='w');self.button(row,'Sync',self.sync,True);self.button(row,'Receive',self.receive)
        self.text(box,'Fresh data only after Sync. Offline values are cached and may be outdated.',9,self.muted)
        self.actions(body)
        box=self.card(body);self.text(box,'Your SegQ collection',18,bold=True)
        entries=[a for data in self.cache.values() for a in (data.get('assets') or [])]
        checked=bool(accounts) and all(a['address'] in self.cache and self.cache[a['address']].get('assets') is not None for a in accounts)
        self.text(box,str(len(entries)) if checked else '—',27,bold=True)
        self.text(box,'Owned inscriptions' if checked else 'Ownership not checked',11,self.muted)
        self.text(box,'Unissued editions and presale reservations are not owned inscriptions.',10,self.muted)
        self.text(body,'No independent security audit. Mainnet spending is not enabled in this preview.',10,self.muted)
    def page_assets(self,body):
        self.text(body,'Indexer-reported holdings',11,self.muted)
        checked=bool(self.store.accounts) and all(a['address'] in self.cache and self.cache[a['address']].get('assets') is not None for a in self.store.accounts)
        assets=[a for data in self.cache.values() for a in (data.get('assets') or [])]
        if not assets:
            card=self.card(body);self.text(card,'No SegQ inscriptions found' if checked else 'Ownership not checked',18,bold=True);self.text(card,'Unissued editions and presale reservations are not owned inscriptions.',11,self.muted)
        for asset in assets:
            card=self.card(body);self.text(card,'SegQ #'+str(asset['edition']).zfill(4),22,bold=True)
            self.text(card,asset['inscription'],9,self.muted)
            self.text(card,asset['address'],9,self.muted)
            row=tk.Frame(card,bg='white');row.pack(anchor='w');self.button(row,'View artwork',lambda number=asset['edition']:webbrowser.open('https://segq.vercel.app/nft.html?id='+str(number)))
        row=tk.Frame(body,bg='white');row.pack(anchor='w');self.button(row,'Sync',self.sync,True)
    def page_vaults(self,body):
        self.actions(body)
        if not self.store.accounts:self.text(body,'Add your first vault',18,self.muted)
        for account in self.store.accounts:
            card=self.card(body);self.text(card,account['label'],18,bold=True)
            self.text(card,'PQSB checked this session' if account['address'] in self.verified else 'Watch only',10,self.muted)
            self.text(card,account['address'],10)
            row=tk.Frame(card,bg='white');row.pack(anchor='w');self.button(row,'Copy address',lambda addr=account['address']:self.copy(addr))
        self.text(body,'An address alone does not prove PQSB protection. Restore its private backup offline to check the script locally.',10,self.muted)
    def page_activity(self,body):
        history={}
        for address,data in self.cache.items():
            for tx in data.get('history') or []:
                entry=history.setdefault(tx['txid'],{'change':0,'confirmed':True})
                entry['change']+=tx['change'];entry['confirmed'] &= tx['confirmed']
        if not history:self.text(body,'No transactions fetched',18,self.muted)
        for txid,tx in history.items():
            box=self.card(body);self.text(box,f"{tx['change']/100000000:+.8f} BTC",20,bold=True)
            self.text(box,'Confirmed' if tx['confirmed'] else 'Pending',10,self.muted)
            self.text(box,txid,9,self.muted)
        self.text(body,'Fresh data only after Sync. Offline values are cached and may be outdated.',11,self.muted)
        if self.updated:self.text(body,time.strftime('%Y-%m-%d %H:%M:%S',time.localtime(self.updated)),12)
    def page_settings(self,body):
        box=self.card(body);self.text(box,'Local ord indexer',18,bold=True)
        self.text(box,'Configure an ord server with address indexing enabled (--index-addresses). Network reads start only when you press Sync.',11,self.muted)
        value=tk.StringVar(value=self.store.ord_url);entry=ttk.Entry(box,textvariable=value,font=self.font);entry.pack(fill='x',pady=(4,14))
        def save():
            previous=self.store.ord_url
            try:self.store.ord_url=core.endpoint(value.get().strip());self.store.save();self.notice='Settings saved';self.render()
            except Exception as error:self.store.ord_url=previous;messagebox.showerror('SegQ Wallet',str(error),parent=self.root)
        row=tk.Frame(box,bg='white');row.pack(anchor='w');self.button(row,'Save settings',save,True);self.button(row,'Go offline',self.offline)
        box=self.card(body);self.text(box,'Privacy and security',18,bold=True);self.text(box,'This wallet stores public addresses only. Vault backups remain in the files you choose. Never upload them.',11,self.muted)
        self.text(box,'No independent security audit. Mainnet spending is not enabled in this preview.',11,self.muted)
        row=tk.Frame(box,bg='white');row.pack(anchor='w');self.button(row,'Verify PQSB engine',self.setup)
    def copy(self,address):self.root.clipboard_clear();self.root.clipboard_append(address);self.notice='Address copied';self.render()
    def receive(self):
        if not self.store.accounts:self.navigate('Vaults');return
        dialog=tk.Toplevel(self.root);dialog.title(self.t('Receive address'));dialog.configure(bg='white');dialog.geometry('760x300');dialog.transient(self.root)
        box=tk.Frame(dialog,bg='white',padx=28,pady=24);box.pack(fill='both',expand=True)
        self.text(box,'Receive address',22,bold=True);self.text(box,'Use a fresh, restore-checked one-time vault for each inscription. Watch-only addresses have no PQSB verification.',11,self.muted,wrap=690)
        choice=ttk.Combobox(box,values=[a['label']+' · '+a['address'] for a in self.store.accounts],state='readonly',width=80);choice.current(len(self.store.accounts)-1);choice.pack(fill='x',pady=12)
        row=tk.Frame(box,bg='white');row.pack(anchor='w');self.button(row,'Copy address',lambda:self.copy(self.store.accounts[choice.current()]['address']))
    def watch(self):
        address=simpledialog.askstring('SegQ Wallet',self.t('Public address'),parent=self.root)
        if not address:return
        label=simpledialog.askstring('SegQ Wallet',self.t('Vault name'),initialvalue=self.t('New vault'),parent=self.root)
        if label is None:return
        try:self.store.add(address.strip(),label);self.navigate('Vaults')
        except Exception as error:messagebox.showerror('SegQ Wallet',str(error),parent=self.root)
    def offline(self):
        self.online=False;self.generation+=1;self.notice='Offline';self.render()
    def run_helper(self,args,timeout=120):
        python=Path(sys.executable)
        if python.name.lower()=='pythonw.exe':python=python.with_name('python.exe')
        self.data.mkdir(parents=True,exist_ok=True)
        return subprocess.run([str(python),'-I','-B',str(HOME/'pqsb_local.py'),*map(str,args)],cwd=self.data,
            env={**os.environ,'PYTHONUTF8':'1','PYTHONIOENCODING':'utf-8'},
            capture_output=True,text=True,encoding='utf-8',errors='replace',check=True,timeout=timeout,
            creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0)).stdout.strip()
    def vault(self,new):
        if self.busy:return
        if self.online:
            messagebox.showinfo('SegQ Wallet',self.t('Disconnect from the internet before creating or restoring a private vault. Continue only when offline and using encrypted storage.'),parent=self.root);return
        if not messagebox.askyesno('SegQ Wallet',self.t('Disconnect from the internet before creating or restoring a private vault. Continue only when offline and using encrypted storage.'),parent=self.root):return
        file=filedialog.asksaveasfilename(parent=self.root,defaultextension='.json',title=self.t('Create a vault')) if new else filedialog.askopenfilename(parent=self.root,title=self.t('Restore a vault'),filetypes=[('JSON','*.json')])
        if not file:return
        if new and Path(file).exists():messagebox.showerror('SegQ Wallet',self.t('File already exists. Choose a NEW filename; keep the existing vault.'),parent=self.root);return
        def work():
            address=self.run_helper(['new' if new else 'restore',file]);core.validate_address(address)
            return address
        def done(address):
            if not any(a['address']==address for a in self.store.accounts):self.store.add(address,Path(file).stem)
            self.verified.add(address);self.notice='Back up the private JSON to a second encrypted drive. Restore that second copy and compare the full address before any deposit.';self.page='Vaults'
        self.task(work,done)
    def setup(self):
        self.task(lambda:self.run_helper(['--check']),lambda result:setattr(self,'notice','Bundled PQSB engine verified'))
    def sync(self):
        if self.busy or not self.store.accounts:return
        if not self.online and not messagebox.askyesno('SegQ Wallet',self.t('Sync sends public addresses to mempool.space and your selected ord indexer. Continue?'),parent=self.root):return
        self.online=True;generation=self.generation;accounts=list(self.store.accounts);url=self.store.ord_url
        def work():
            result={};failed=[]
            for account in accounts:
                if generation!=self.generation:break
                try:result[account['address']]=core.sync_address(account['address'],url)
                except Exception:failed.append(account['address'])
            return result,failed
        def done(value):
            if generation!=self.generation:return
            result,failed=value;self.cache.update(result)
            if result:self.updated=time.time()
            self.notice='Sync failed. Check your network and indexer settings. Previous values are retained as stale.' if failed else 'Sync incomplete' if any(v.get('asset_error') or v.get('history') is None for v in result.values()) else 'Sync complete'
        self.task(work,done)
    def task(self,work,done):
        self.busy=True;self.notice='Working…';self.render()
        def worker():
            try:self.messages.put((done,work(),None))
            except Exception as error:self.messages.put((done,None,error))
        threading.Thread(target=worker,daemon=True).start()
    def poll(self):
        while not self.messages.empty():
            done,value,error=self.messages.get();self.busy=False
            try:
                if error:
                    if isinstance(error,FileNotFoundError):text='Required program or folder missing. Install Python and Git, then run Install Espresso online.'
                    elif isinstance(error,subprocess.CalledProcessError):
                        stderr=error.stderr or ''
                        if isinstance(stderr,bytes):stderr=stderr.decode('utf-8',errors='replace')
                        if 'No module named' in stderr:text='The PQSB engine is incomplete. Open Settings and install the engine online, then disconnect.'
                        elif 'Validation failed' in stderr:text='Vault validation failed: existing filename, wrong Espresso revision, modified source, or incompatible vault file. Keep the original file.'
                        else:text='Helper command failed (exit '+str(error.returncode)+'). Keep existing files. Check Python, Git and Espresso setup.'
                    else:text='Operation failed ('+type(error).__name__+'). Keep your existing vault files.'
                    self.notice=text;messagebox.showerror('SegQ Wallet',self.t(text),parent=self.root)
                else:done(value)
            except Exception as failure:self.notice='Operation failed ('+type(failure).__name__+'). Keep your existing vault files.'
            self.render()
        self.root.after(100,self.poll)

if __name__=='__main__':
    root=tk.Tk()
    if '--self-test' in sys.argv:
        root.withdraw()
        import tempfile
        with tempfile.TemporaryDirectory() as directory:
            app=Wallet(root,Path(directory)/'public.json')
            for code,_ in locales.LANGUAGES:
                app.locale=code
                for page in ['Overview','Assets','Vaults','Activity','Settings']:app.navigate(page);root.update_idletasks()
            assert not app.online and app.cache=={}
        root.destroy();sys.exit(0)
    try:app=Wallet(root,Path(sys.argv[sys.argv.index('--profile-dir')+1])/'wallet-public.json' if '--profile-dir' in sys.argv else None)
    except Exception as error:
        root.withdraw();messagebox.showerror('SegQ Wallet','Could not read the public wallet file. It has not been overwritten.\n'+type(error).__name__,parent=root);root.destroy();sys.exit(1)
    root.mainloop()
