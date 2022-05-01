## 版权许可

对于本站的原创内容：

* 如无特别说明，所有文字或媒体内容以 [知识共享 署名-相同方式共享 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 许可协议（CC BY-SA 4.0）提供。  
![CC BY-SA 4.0 标志](https://licensebuttons.net/l/by-sa/4.0/80x15.png)

* 如无特别说明，所有程序源码以 [MIT 许可证](https://opensource.org/licenses/MIT) 提供。  
![MIT 许可证标志](https://img.shields.io/badge/license-MIT-blue)

本站的转载内容遵循其来源的版权许可。

## 隐私政策

在本站公开提供的所有功能中，只有留言板功能需要用到用户的身份信息。

留言时的身份信息包括用户在 <slot id="userid-types">网站提供的数种</slot> 账号之中所选的一种。这些信息由用户主动填写，可选择在用户的设备上本地保存。

仅在用户留言时，这些信息被传输到网站服务器上。这时，它们将用于识别用户的身份，并可以用作在每条留言上提供所显示的头像。

用户应该了解到，这些信息是附加在所提交的留言中的，在提交到本站后，会和留言一起对每一个访问者公开可见，并长期保留。

用户随时可以通过本站提供的联系方式，请求网站提供者删除已经提交的个人数据，但因管理、法规或安全需要而必须保留的数据除外。

除此之外，本站不保留任何能用于精确识别访问者的信息。

<script defer>
    fetch('/m').then(r => r.text())
        .then(r => {
            let msgboardPage = (new DOMParser()).parseFromString(r, 'text/html');
            let idtypes = msgboardPage.getElementById('idtype-select');
            let idtypeList = '';

            for (const option of idtypes) {
                idtypeList += option.innerText + '、';
            }

            idtypeList = idtypeList.slice(0, -1);
            document.getElementById('userid-types').innerText = idtypeList;
        });
</script>