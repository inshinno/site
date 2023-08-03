import md5 from 'md5'

let formAvailable = false

let nameField: HTMLInputElement
let idTypeSelect: HTMLSelectElement
let idField: HTMLInputElement
let msgField: HTMLTextAreaElement

let charCounter: HTMLOutputElement
let fieldAvatar: HTMLImageElement
let saveToggle: HTMLInputElement

let footer: HTMLElement
let pField: HTMLDataElement
let lastTitleField: HTMLDataElement

let lang: string

let ansiUp = null

const setElementVariables = () => {
    lang = document.documentElement.lang

    const submitButton = document.querySelector('#form button')

    if (submitButton) {
        formAvailable = true

        charCounter = document.createElement('output')
        submitButton.parentElement.insertAdjacentElement('afterbegin', charCounter)

        nameField = document.querySelector('#form input[name="name"]')
        idTypeSelect = document.querySelector('#form select[name="idType"]')
        idField = document.querySelector('#form input[name="id"]')
        msgField = document.querySelector('#form textarea[name="content"]')

        fieldAvatar = document.querySelector('#form header>img')
        saveToggle = document.querySelector('#form #save-toggle')
    }

    footer = document.querySelector('#messages>footer')
    pField = document.querySelector('#templates #p')
    lastTitleField = document.querySelector('#templates #last-title')
}

const getCookie = (name: string) => decodeURIComponent(
    document.cookie.replace(
        new RegExp(`(?:(?:^|.*;\\s*)${name}\\s*\\=\\s*([^;]*).*$)|^.*$`),
        '$1'
    )
)

const avatarURL = (id: string, idType: number) => {
    switch (idType) {
        case 0:
            return `https://gravatar.loli.net/avatar/${md5(id.toLowerCase())}`
        case 1:
            return `https://q1.qlogo.cn/g?b=qq&nk=${id}&s=640`
        case 2:
            return `https://avatars.githubusercontent.com/${id}?size=48`
        case 234:
            return 'data:,'
    }
}

const updateFieldAvatar = () => {
    if (idField.checkValidity()) {
        const url = avatarURL(
            idField.value.trim(), parseInt(idTypeSelect.value)
        )
        if (url) {
            fieldAvatar.src = url
            fieldAvatar.onerror = () => {
                fieldAvatar.removeAttribute('src')
                fieldAvatar.onerror = null
            }
        }
    } else {
        fieldAvatar.removeAttribute('src')
    }
}

const formatAnsi = async () => {
    const preBlocks: NodeListOf<HTMLPreElement> = (
        document.querySelectorAll('#messages pre')
    )
    for (const pre of Array.from(preBlocks)) {
        if (!ansiUp) {
            const AnsiUp = (await import('ansi_up')).default
            ansiUp = new AnsiUp()
        }

        pre.innerHTML = ansiUp.ansi_to_html(pre.innerText)
    }
}

const formValid = () => {
    for (const e of [nameField, idField]) {
        e.value = e.value.trim()
        if (!e.reportValidity()) return false
    }

    return true
}

function updateIdSaves() {
    const entries = [
        ['name', nameField.value],
        ['idType', idTypeSelect.value],
        ['id', idField.value]
    ]

    for (const [name, value] of entries) {
        document.cookie = `${name}=${encodeURIComponent(value)}; path=/`
    }
}

const clearIdSaves = () => {
    for (const entry of ['name', 'idType', 'id']) {
        document.cookie = `${entry}=; path=/; expires=Thu, 01 Jan 1970 00:00:00 GMT`
    }
}

const saveToggled = () => {
    if (saveToggle.checked) {
        if (!formValid()) {
            saveToggle.checked = false
            return
        }

        const cookieMsg = (
            saveToggle.parentElement
                .getElementsByTagName('template')[0].innerHTML
        )
        saveToggle.checked = window.confirm(cookieMsg)
    }

    if (saveToggle.checked) {
        updateIdSaves()
    } else {
        clearIdSaves()
    }
}

const idTypeChange = () => {
    const typeno = parseInt(idTypeSelect.value)
    idField.type = ['email', 'number', 'text'][typeno]
}

const idChange = () => {
    updateFieldAvatar()

    if (formValid()) {
        if (saveToggle.checked) {
            updateIdSaves()
        }
    }
}

const messageKeyUp = (e?: KeyboardEvent) => {
    charCounter.innerText = msgField.value.length.toLocaleString(lang)

    if (e && e.ctrlKey && e.key === 'Enter') {
        messageSubmit()
    }
}

const setFormMessage = (message: string) => {
    msgField.value = message
    messageKeyUp()
}

const addFormListeners = () => {
    idTypeSelect.addEventListener('change', idTypeChange)

    for (const e of [idField, idTypeSelect, nameField]) {
        e.addEventListener('change', idChange)
    }

    saveToggle.addEventListener('change', saveToggled)

    msgField.addEventListener('keyup', messageKeyUp)
}

const initForm = () => {
    const savedName = getCookie('name')

    if (savedName) {
        saveToggle.checked = true
        nameField.value = savedName
        idTypeSelect.value = getCookie('idType')
        idField.value = getCookie('id')

        updateFieldAvatar()
    }

    addFormListeners()

    idTypeChange()
    setFormMessage('')

    idTypeSelect.disabled = false
    saveToggle.disabled = false
}

const getPageNum = () => {
    return parseInt(pField.value)
}

const setPageNum = (n: number) => {
    pField.value = n.toString()
}

const loadMessages = () => {
    const nextText = document.querySelector('#templates #footer-next').innerHTML
    const loadingText = document.querySelector('#templates #footer-loading').innerHTML
    const endingText = document.querySelector('#templates #footer-end').innerHTML

    if (!footer) {
        footer = document.createElement('footer')
        document.querySelector('#messages').appendChild(footer)
    }

    footer.innerText = loadingText

    const query = [
        ...(
            new URLSearchParams(window.location.search).get('234bot') === 'yes'
                ? ['234bot=yes']
                : []
        ),
        'format=json',
        `p=${getPageNum()}`
    ].join('&')

    fetch(`./?${query}`).then(r => r.json())
        .then(result => {
            setPageNum(result.p + 1)
            document.title = document.title.replace(lastTitleField.value, result.title)
            lastTitleField.value = result.title

            // from msgboard.jinja
            for (const e of result.messages) {
                const section = document.createElement('section')
                const header = document.createElement('header')

                const img = document.createElement('img')
                img.width = img.height = 48
                img.alt = '( ´･･)ﾉ'
                img.src = encodeURI(avatarURL(e['id'], e['id_type']))
                header.appendChild(img)

                const div = document.createElement('div')
                div.append(e['name'])
                div.innerHTML += '&ensp;'

                const time = document.createElement('time')
                time.innerText = new Date(e['timestamp']).toLocaleString(lang)
                div.appendChild(time)
                header.appendChild(div)
                section.appendChild(header)

                if (e['id_type'] == 234) {
                    const pre = document.createElement('pre')
                    const output = document.createElement('output')
                    output.innerText = e['content']
                    pre.appendChild(output)
                    section.appendChild(pre)
                } else {
                    for (const line of e['content'].split('\n')) {
                        const pre = document.createElement('pre')
                        pre.innerText = line
                        section.appendChild(pre)
                    }
                }

                footer.insertAdjacentElement('beforebegin', section)
            }

            formatAnsi()

            if (result.end) {
                footer.innerText = endingText
            } else {
                const nextQuery = new URLSearchParams(window.location.search)
                nextQuery.set('p', getPageNum().toString())

                footer.innerHTML = `<a href="?${nextQuery.toString()}">${nextText}</a>`
                checkViewportAndLoad()
            }
        })
}

const resetListMessages = () => {
    document.querySelectorAll('#messages>section').forEach(s => s.remove())
    setPageNum(0)
    loadMessages()
}

const formatInitialMessages = () => {
    const avatars: NodeListOf<HTMLImageElement> = (
        document.querySelectorAll('#messages section header img')
    )
    for (const img of Array.from(avatars)) {
        const id = img.dataset.id
        const idType = parseInt(img.dataset.idType)

        img.src = avatarURL(id, idType)

        img.removeAttribute('data-id')
        img.removeAttribute('data-id-type')
    }

    const timestamps: NodeListOf<HTMLTimeElement> = (
        document.querySelectorAll('#messages section header time')
    )
    for (const t of Array.from(timestamps)) {
        t.innerText = new Date(t.innerText).toLocaleString(lang)
    }

    formatAnsi()
}

const checkViewportAndLoad = () => {
    if (footer &&
        footer.children[0]?.tagName.toLowerCase() === 'a' && (
            window.innerHeight * 1.2 + window.scrollY
            > document.body.scrollHeight
        )) {
        loadMessages()
    }
}

const addScrollListener = () => {
    checkViewportAndLoad()
    window.addEventListener('scroll', checkViewportAndLoad)
}

window.addEventListener('DOMContentLoaded', () => {
    setElementVariables()
    if (formAvailable) initForm()
    formatInitialMessages()
    addScrollListener()
})

const messageSubmit = () => {
    if (!formValid()) return false

    // keep the content as is, don't trim
    // setFormMessage(msgField.value.trim())
    if (msgField.value.trim() === '') {
        setFormMessage('')
    }
    if (!msgField.reportValidity()) return false

    const form = new FormData()
    form.append('name', nameField.value)
    form.append('id', idField.value)
    form.append('idType', idTypeSelect.value)
    form.append('content', msgField.value)

    fetch('.', { method: 'POST', body: form }).then(r => {
        if (r.ok) {
            setFormMessage('')
            resetListMessages()
        }
    })

    msgField.focus()
    return false
}

window['messageSubmit'] = messageSubmit
