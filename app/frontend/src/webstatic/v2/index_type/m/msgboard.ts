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
            document.title = result.title

            for (const e of result.messages) {
                footer.insertAdjacentHTML('beforebegin',
                    '<section>' +
                    '<header>' +
                    '<img width="48" height="48" alt="( ´･･)ﾉ" ' +
                    `src="${encodeURI(avatarURL(e['id'], e['id_type']))}">` +
                    `<div>${e['name']}&ensp;` +
                    `<time>${new Date(e['timestamp']).toLocaleString(lang)}</time></div>` +
                    '</header>' +
                    (
                        e['id_type'] == 234
                            ? `<pre>${e['content']}</pre>`
                            : e['content'].split('\n').map(line => `<p>${line}</p>`).join('')
                    ) +
                    '</section>'
                )
            }

            formatAnsi()

            if (result.end) {
                footer.innerText = endingText
            } else {
                footer.innerText = ''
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
    if (footer && !footer.innerText && (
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
    if (!msgField.reportValidity()) return false

    const form = new FormData()
    form.append('name', nameField.value)
    form.append('id', idField.value)
    form.append('idType', idTypeSelect.value)
    form.append('content', msgField.value)

    fetch('./?action=put', { method: 'POST', body: form }).then(r => {
        if (r.ok) {
            setFormMessage('')
            resetListMessages()
        }
    })

    msgField.focus()
    return false
}

window['messageSubmit'] = messageSubmit
