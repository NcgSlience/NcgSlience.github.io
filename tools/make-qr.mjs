import QRCode from 'qrcode'
import fs from 'node:fs'

const text = '骗你的～本站全部免费，谢谢你的好心 ❤️'
const targets = [
  ['tools/qr-wechat.png', '#111827'],
  ['tools/qr-alipay.png', '#111827']
]

fs.mkdirSync('tools', { recursive: true })
for (const [file, dark] of targets) {
  await QRCode.toFile(file, text, {
    errorCorrectionLevel: 'Q',
    margin: 2,
    width: 480,
    color: { dark, light: '#ffffff' }
  })
  console.log('written', file)
}
