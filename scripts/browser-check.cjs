const assert = require('node:assert/strict')
const {spawn} = require('node:child_process')
const {randomBytes} = require('node:crypto')
const {existsSync, mkdirSync, mkdtempSync, rmSync, rmdirSync} = require('node:fs')
const net = require('node:net')
const {tmpdir} = require('node:os')
const {join, resolve} = require('node:path')
const {once} = require('node:events')

const root = resolve(__dirname, '..')
const optionalModules = join(root, '.tools', 'node_modules', 'playwright-core')
const {chromium} = require(existsSync(optionalModules) ? optionalModules : 'playwright-core')
const screenshots = join(root, 'docs', 'screenshots')
const key = randomBytes(24).toString('hex')
const python = process.env.ENTREFIO_VERIFY_PYTHON || join(root, '.venv', process.platform === 'win32' ? 'Scripts/python.exe' : 'bin/python')
const chrome = process.env.ENTREFIO_CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe'

async function localPort() {
  const socket = net.createServer().listen(0, '127.0.0.1')
  await once(socket, 'listening')
  const {port} = socket.address()
  await new Promise(resolve => socket.close(resolve))
  return port
}

async function exercise(providerUnavailable = false) {
  const work = mkdtempSync(join(tmpdir(), 'entrefio-browser-'))
  mkdirSync(screenshots, {recursive: true})
  const port = await localPort()
  const origin = `http://127.0.0.1:${port}`
  const server = spawn(python, ['-m', 'uvicorn', 'backend.api:app', '--host', '127.0.0.1', '--port', String(port)], {
    cwd: root,
    env: {...process.env, ENTREFIO_DB: join(work, 'sandbox.sqlite'), ENTREFIO_OPERATOR_KEY: key, ENTREFIO_OFFLINE: '1',
      ...(providerUnavailable && {ENTREFIO_OFFLINE: '0', LLM_MODEL: 'local-test', LLM_API_KEY: 'local-test',
        LLM_BASE_URL: 'http://127.0.0.1:1/v1'})},
    stdio: ['ignore', 'ignore', 'inherit'],
  })
  let browser
  try {
    let online = false
    for (let attempt = 0; attempt < 40 && !online; attempt++) {
      online = await fetch(origin + '/api/dashboard').then(result => result.ok).catch(() => false)
      if (!online) await new Promise(resolve => setTimeout(resolve, 250))
    }
    assert(online, 'A aplicação local precisa iniciar.')
    browser = await chromium.launch(existsSync(chrome) ? {executablePath: chrome} : {})
    const page = await browser.newPage({viewport: {width: 1440, height: 900}})
    const errors = []
    page.on('pageerror', error => errors.push(error.message))
    const button = name => page.getByRole('button', {name, exact: true})
    const heading = name => page.getByRole('heading', {name, exact: true})
    const text = name => page.getByText(name, {exact: true})
    const wait = locator => locator.first().waitFor()
    const screenshot = async name => {
      const original = page.viewportSize()
      for (const [width, height] of [[1440,900], [1280,720], [390,844]]) {
        await page.setViewportSize({width, height})
        await page.evaluate(() => document.fonts.ready)
        assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width, name)
        if (process.env.ENTREFIO_CAPTURE_WORKSPACE_ONLY === "1" && name !== "desktop-investigacao") continue
        const canonical = width === (name.startsWith('mobile-') ? 390 : 1440)
        const folder = canonical ? screenshots : join(screenshots, 'responsive', width + 'x' + height)
        mkdirSync(folder, {recursive: true})
        await page.screenshot({path: join(folder, name + '.png'), fullPage: true})
      }
      await page.setViewportSize(original)
    }
    const request = async pathname => {
      const response = await fetch(origin + '/api' + pathname)
      assert.equal(response.status, 200)
      return response.json()
    }

    await page.route('**/api/dashboard', route => route.fulfill({status: 503, json: {detail: 'Falha de carga controlada.'}}))
    await page.goto(origin)
    await wait(text('Falha de carga controlada.'))
    await page.unroute('**/api/dashboard')
    await button('Recarregar dados').click()
    await wait(button('Abrir investigação'))
    if (!providerUnavailable) {
      await wait(text('Determinístico offline'))
      await screenshot('desktop-visao-operacional')
    }
    await page.reload()
    await page.locator('.skip').focus()
    await page.keyboard.press('Enter')
    assert.equal(await page.evaluate(() => document.activeElement.id), 'conteudo')
    await button('Chave do operador').click()
    await page.getByLabel('Chave do operador', {exact: true}).fill(key)
    await button('Usar chave').click()

    await button('Abrir investigação').click()
    await wait(text('Recebimento HTTP 200'))
    await button('Executar investigação').click()
    await wait(heading('Diagnóstico'))
    await wait(text('determinístico offline'))
    if (providerUnavailable) {
      await wait(page.getByText('Foi utilizado o roteiro determinístico.', {exact: false}))
      assert.deepEqual(errors, [])
      console.log('Chrome: provedor local indisponível, modo efetivo e motivo exibidos.')
      return
    }
    await wait(text('get_destination_state'))
    const exported = page.getByRole('link', {name: 'Exportar investigação em JSON'})
    const href = await exported.getAttribute('href')
    const report = JSON.parse(decodeURIComponent(href.slice(href.indexOf(',') + 1)))
    assert.equal(report.incident_id, 'INC-0001')
    assert.equal(report.snapshot_current, true)
    assert(report.calls.every((call, index) => call.step === index + 1))
    await screenshot('desktop-investigacao')
    const evidence = page.locator('.claim-list button').first()
    const evidenceId = await evidence.getAttribute('title')
    await evidence.focus()
    await page.keyboard.press('Enter')
    assert.equal(await page.evaluate(() => document.activeElement.closest('li')?.id), evidenceId)
    assert.equal(await page.locator(`[id="${evidenceId}"] details`).getAttribute('open'), '')
    await screenshot('desktop-evidencia')
    await button('Recuperação').click()
    const a = await request('/incidents/INC-0001')
    await button('Simular recuperação').click()
    await wait(text('Elegível'))
    assert.deepEqual((await request('/incidents/INC-0001')).snapshot, a.snapshot)
    await screenshot('desktop-dry-run')
    await page.getByRole('checkbox').check()
    await button('Aprovar recuperação').click()
    await wait(button('Executar recuperação'))
    await screenshot('desktop-aprovacao')
    await button('Executar recuperação').click()
    await wait(text('A verificar'))
    await button('Verificar resultado').click()
    await wait(text('Consistência confirmada'))
    await screenshot('desktop-recuperacao-verificada')
    assert.equal((await request('/incidents/INC-0001')).incident.status, 'resolvido')
    assert.equal((await request('/incidents/INC-0001')).investigation.snapshot_current, false)

    await button('Voltar aos incidentes').click()
    await page.getByRole('textbox', {name: 'Buscar incidentes'}).fill('sem resultado esperado')
    await wait(text('Nenhum incidente encontrado.'))
    await page.getByRole('textbox', {name: 'Buscar incidentes'}).fill('')
    await screenshot('desktop-central-incidentes')
    await button('Acesso sem pagamento').click()
    await button('Executar investigação').click()
    await wait(heading('Diagnóstico'))
    await button('Recuperação').click()
    const b = await request('/incidents/INC-0002')
    await button('Simular recuperação').click()
    await wait(text('Bloqueado'))
    assert.equal(await button('Aprovar recuperação').count(), 0)
    assert.deepEqual((await request('/incidents/INC-0002')).snapshot, b.snapshot)
    await screenshot('desktop-plano-bloqueado')

    await button('Investigações').click()
    await wait(heading('Investigações'))
    await screenshot('desktop-fila-investigacoes')
    await button('Fila de recuperação').click()
    await wait(heading('Recuperação supervisionada'))
    await screenshot('desktop-fila-recuperacao')
    await button('Abrir INC-0002').click()
    await wait(heading('Plano de recuperação'))
    await button('Laboratório').click()
    await wait(heading('Injetar cenário'))
    await screenshot('desktop-laboratorio')
    await page.getByLabel('Cenário', {exact: true}).selectOption('incomplete')
    await button('Injetar falha ou controle').click()
    await wait(heading('Dados incompletos'))
    await button('Executar investigação').click()
    await wait(heading('Informações ausentes'))
    await page.setViewportSize({width: 390, height: 844})
    await screenshot('mobile-informacao-insuficiente')
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), 390)
    await page.setViewportSize({width: 1440, height: 900})

    await button('Auditoria').click()
    for (const kind of ['aprovada', 'executada', 'verificada']) await wait(text('recuperacao.' + kind))
    await screenshot('desktop-auditoria')
    await button('Laboratório').click()
    await button('Restaurar dados').click()
    await button('Confirmar restauração').click()
    await wait(text('Restauro concluído.'))
    assert.equal((await request('/dashboard')).metrics.resolved, 0)
    await page.setViewportSize({width: 390, height: 844})
    await button('Visão operacional').click()
    await wait(heading('Visão operacional'))
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), 390)
    await screenshot('mobile-visao-operacional')
    assert.deepEqual(errors, [])
    console.log('Chrome: cenários A, B e C, teclado, erro de carga, restauro e largura móvel verificados.')
  } finally {
    if (browser) await browser.close()
    if (server.exitCode === null && server.signalCode === null) {
      const closed = once(server, 'exit')
      server.kill()
      await closed
    }
    // Only the temporary database created by this run is removed.
    for (const name of ['sandbox.sqlite', 'sandbox.sqlite-journal', 'sandbox.sqlite-wal', 'sandbox.sqlite-shm']) {
      rmSync(join(work, name), {force: true})
    }
    rmdirSync(work)
  }
}

exercise().then(() => exercise(true)).catch(error => { console.error(error); process.exitCode = 1 })
