$("head").append(`
  <script src="a72patterns.js"></script>
  <script src="animate72.js"></script>
  <script src="animate18.js"></script>
`);

function updateDemoList() {
  $.getJSON("base/q", $("#search-box").val(), function (result) {
    $("#links").empty();

    $.each(result, function (i, field) {
      let badgeClass = field.rating > 0 ? "success" : "warning";

      $("#links").prepend(`
        <li class="btn" data-storage="${field.storage}">
          <img src="base/${field.storage}/cover.jpg">
          ${field.name}
          <span class="badge badge-${badgeClass}">${field.rating}</span>
        </li>
      `);
    });
  });
}

var routes = ["#first-jumbotron", "#upload-ui", "#show-ui"];
var currentOnShow = routes.join(",");

function routeTo(r) {
  $(currentOnShow).hide();
  $(currentOnShow).children("canvas").removeAttr("data-runnable");

  $(currentOnShow = r).fadeIn(100);
  $(currentOnShow).children("canvas").attr("data-runnable", true);
}

var currentDemoStorage;

$(document).ready(function () {
  routeTo("#first-jumbotron");


  $("#search-box").bind("input propertychange", updateDemoList);

  $("#links").on("click", "li", function () {
    currentDemoStorage = $(this).attr("data-storage");
    rate = 0;
    $("#demo-like, #demo-dislike").removeClass("active");

    $("#show-img").css("visibility", "hidden");
    $("#show-img").attr("src", "");
    $("#show-title").text("");
    $("#show-rating").text("");
    $("#show-uploader").text("");
    $("#show-date").text("");

    routeTo("#show-ui");

    $.getJSON("base/detail/" + currentDemoStorage, function (result) {
      if (result == null) {
        alert($("#show-errmsg-lost").text().trim());
        updateDemoList();
        routeTo("#first-jumbotron");
        return;
      }

      $("#show-title").text(result.name);

      let badgeClass = result.rating > 0 ? "success" : "warning";
      $("#show-rating").attr("class", `badge badge-${badgeClass}`)
      $("#show-rating").text(result.rating);

      $("#show-uploader").text(result.uploader);

      let dateObj = new Date(result.date);
      let dateLocale = document.documentElement.lang;
      $("#show-date").text(dateObj.toLocaleDateString(dateLocale));

      $("#show-img").attr("src", `base/${currentDemoStorage}/cover.jpg`);
      $("#show-img").css("visibility", "visible");
    });
  });


  $("#add-btn").click(function () {
    routeTo("#upload-ui");
  });

  $("#uploading-indicator").hide();

  $(".alert .close").click(function () {
    $(this).parent().fadeOut(200);
  });

  $("#upload-group svg.bi-check2-square").hide();
  $("#upload-group svg.bi-sticky").show();
  $("#upload-submit").prop("disabled", true);

  function disableUpload() {
    $("#upload-group svg.bi-check2-square").hide();
    $("#upload-group svg.bi-sticky").show();
    $("#upload-field").val(null);
    $("#upload-submit").prop("disabled", true);
  }

  $("#upload-field").change(function () {
    $("#uploading-indicator:visible").fadeOut(200);

    let pendUpload = $("#upload-field").val()
    if (!pendUpload) {
      disableUpload();
      return;
    }

    let ext = pendUpload.split(".").pop().toLowerCase();
    let acceptExt = ["ogm", "wmv", "mpg", "webm", "oqv",
      "mov", "asx", "mpeg", "mp4", "m4v", "avi",
      "tiff", "pjp", "jfif", "gif", "svg", "bmp",
      "png", "jpeg", "svgz", "jpg", "webp", "ico",
      "xbm", "dib", "tif", "pjpeg", "avif"];

    if (!acceptExt.includes(ext)) {
      $("#upload-errmsg-type").fadeIn(200);
      disableUpload();
      return;
    } else {
      $("#upload-errmsg-type").fadeOut(200);
    }

    if ($("#upload-field")[0].files[0].size > 104857600) {
      $("#upload-errmsg-size").fadeIn(200);
      disableUpload();
      return;
    } else {
      $("#upload-errmsg-size").fadeOut(200);
    }

    $("#upload-group svg.bi-sticky").hide();
    $("#upload-group svg.bi-check2-square").show();
    $("#upload-submit").prop("disabled", false);
  });

  $("head").append(`
    <script src="https://pv.sohu.com/cityjson"></script>
  `);

  $("#upload-submit").click(function () {
    function refreshUploadProgress(e) {
      let percentage = Math.floor(e.loaded / e.total * 100.0) + "%";
      $("#upload-progress .progress-bar").css("width", percentage);
      $("#upload-progress-val").text(percentage);
    }

    function uploadDone() {
      $("#upload-progress").fadeOut(200);
      $("#upload-group *").attr("disabled", false);
      $("#upload-form input").attr("disabled", false);
      disableUpload();
    }

    let nameField = $("#upload-name").val();
    if (nameField == "") {
      nameField = $("#upload-field")[0].files[0].name;
    }

    let uploaderField = $("#upload-uploader").val();
    if (uploaderField == "") {
      uploaderField = returnCitySN.cip;
    }

    let postData = new FormData();
    postData.append("file", $("#upload-field")[0].files[0]);
    postData.append("name", nameField);
    postData.append("uploader", uploaderField);

    $.ajax({
      url: "base/add",
      type: "post",
      data: postData,
      processData: false,
      contentType: false,
      timeout: -1,
      error: function () {
        $("#upload-failed").fadeIn(200);
        uploadDone();
      },
      success: function () {
        $("#upload-success").fadeIn(200);
        uploadDone();
      },
      xhr: function () {
        let xhr = $.ajaxSettings.xhr();
        xhr.upload.addEventListener('progress',
          refreshUploadProgress, false);
        return xhr;
      }
    });

    $("#upload-failed, #upload-success").hide();
    refreshUploadProgress({ loaded: 0, total: 1 });
    $("#upload-progress").show();

    $("#uploading-indicator").fadeIn(200);
    $("#upload-group *").attr("disabled", true);
    $("#upload-form input").attr("disabled", true);
    $("#upload-submit").prop("disabled", true);
  });


  var rate = 0;

  function updateRate(newRate) {
    $.post("base/rate", {
      "dr": newRate - rate,
      "id": currentDemoStorage
    }, function (updatedRate) {
      let pends = "#show-rating, #links li[data-storage=\""
        + currentDemoStorage + "\"] .badge";

      let badgeClass = updatedRate > 0 ? "success" : "warning";
      $(pends).attr("class", `badge badge-${badgeClass}`)
      $(pends).text(updatedRate);
    });

    rate = newRate;
  }

  $("#demo-like").click(function () {
    if (!$("#demo-like").hasClass("active")) {
      $("#demo-dislike").removeClass("active");
      updateRate(1);
    } else {
      updateRate(0);
    }
  });

  $("#demo-dislike").click(function () {
    if (!$("#demo-dislike").hasClass("active")) {
      $("#demo-like").removeClass("active");
      updateRate(-1);
    } else {
      updateRate(0);
    }
  });


  $("#display-btn").click(function () {
    let param = "id=" + encodeURI(currentDemoStorage);

    if (langParam != undefined) {
      param += "&" + langParam;
    }

    location.href = "display?" + param;
  });

  $("#delete-btn").click(function () {
    $("#delete-confirm").fadeIn(200);
  });

  $("#delete-confirm").hide();

  $("#delete-confirm-y").click(function () {
    $.post("base/del", {
      "id": currentDemoStorage
    });
    $.post("base/del", {
      "id": currentDemoStorage
    }, function () {
      updateDemoList();
      routeTo("#first-jumbotron");
    });

    $("#delete-confirm").fadeOut(200);
  });

  $("#delete-confirm-n").click(function () {
    $("#delete-confirm").fadeOut(200);
  });
});